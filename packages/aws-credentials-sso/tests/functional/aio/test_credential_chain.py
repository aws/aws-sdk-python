#  Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
#  SPDX-License-Identifier: Apache-2.0

import json
from collections.abc import Callable
from datetime import timedelta
from pathlib import Path

from aws_sdk_s3.aio.client import AsyncS3Client
from aws_sdk_s3.aio.config import AsyncS3Config
from aws_sdk_s3.models import ListBucketsInput
from smithy_aws_core.aio.identity import AsyncIdentityChain
from smithy_http.identity import TokenIdentity

from .._transports import (
    REFRESHED_ACCESS_TOKEN,
    REFRESHED_REFRESH_TOKEN,
    AsyncCredentialSourceTransport,
    requests_to,
    signing_access_key,
)
from ..conftest import (
    ACCOUNT_ID,
    ROLE_NAME,
    SESSION_NAME,
    SSO_PROFILE_KEYS,
    SSO_REGION,
    SSO_SESSION_SECTION,
    START_URL,
)

# CAUTION: these tests pin the order credential sources are tried in. Customers rely
# on it staying the same across upgrades, whatever the specification says.


async def test_sso_profile_is_tried_after_web_identity_and_before_process(
    tmp_path: Path, cache_token: Callable[..., Path], credential_process: str
) -> None:
    """Removing each credential source in chain order hands over to the next."""
    token_file = tmp_path / "web_identity_token"
    token_file.write_text("web-identity-token")
    cache_token(access_token="cached-token", expires_in=timedelta(hours=8))

    # Profile web identity
    (tmp_path / "config").write_text(
        "[default]\nregion = us-west-2\n"
        "role_arn = arn:aws:iam::123456789012:role/profile-role\n"
        f"web_identity_token_file = {token_file}\n"
        f"{SSO_PROFILE_KEYS}"
        f"credential_process = {credential_process}\n"
        f"{SSO_SESSION_SECTION}"
    )
    assert await _signing_access_key() == "AssumeRoleWithWebIdentity.profile-role"

    # Profile SSO session (with the session's values repeated on the profile;
    # matching values are accepted)
    (tmp_path / "config").write_text(
        "[default]\nregion = us-west-2\n"
        f"{SSO_PROFILE_KEYS}"
        f"sso_region = {SSO_REGION}\nsso_start_url = {START_URL}\n"
        f"credential_process = {credential_process}\n"
        f"{SSO_SESSION_SECTION}"
    )
    assert await _signing_access_key() == f"SSO.{ROLE_NAME}.cached-token"

    # Profile credential process
    (tmp_path / "config").write_text(
        f"[default]\nregion = us-west-2\ncredential_process = {credential_process}\n"
    )
    assert await _signing_access_key() == "PROCESS_AKID"


async def test_legacy_sso_profile_is_skipped_for_the_next_source(
    tmp_path: Path, cache_token: Callable[..., Path], credential_process: str
) -> None:
    """A profile in the legacy SSO format (no sso_session) isn't an SSO source."""
    cache_token(access_token="cached-token", expires_in=timedelta(hours=8))
    (tmp_path / "config").write_text(
        "[default]\nregion = us-west-2\n"
        f"sso_account_id = {ACCOUNT_ID}\nsso_role_name = {ROLE_NAME}\n"
        f"sso_region = {SSO_REGION}\nsso_start_url = {START_URL}\n"
        f"credential_process = {credential_process}\n"
    )

    transport = await _list_buckets()

    assert signing_access_key(transport) == "PROCESS_AKID"
    assert requests_to(transport, "portal.sso.") == []


async def test_token_chain_resolves_the_sessions_cached_token(
    tmp_path: Path, cache_token: Callable[..., Path]
) -> None:
    """A profile that only names an sso-session is the token chain's SSO source."""
    cache_token(access_token="cached-token", expires_in=timedelta(hours=8))
    (tmp_path / "config").write_text(
        f"[default]\nregion = us-west-2\nsso_session = {SESSION_NAME}\n"
        f"{SSO_SESSION_SECTION}"
    )
    transport = AsyncCredentialSourceTransport()

    chain = await AsyncIdentityChain.create(TokenIdentity, http_client=transport)
    token = await chain.get_identity(properties={})

    assert token.token == "cached-token"
    assert transport.captured_requests == []


async def test_sso_requests_are_unsigned_and_sent_to_sso_region(
    tmp_path: Path, cache_token: Callable[..., Path]
) -> None:
    cache_token(access_token="cached-token", expires_in=timedelta(hours=8))
    (tmp_path / "config").write_text(
        f"[default]\nregion = us-west-2\n{SSO_PROFILE_KEYS}{SSO_SESSION_SECTION}"
    )

    transport = await _list_buckets()

    (sso_request,) = requests_to(transport, "portal.sso.")
    assert sso_request.destination.host == f"portal.sso.{SSO_REGION}.amazonaws.com"
    assert "Authorization" not in sso_request.fields
    assert sso_request.fields["x-amz-sso_bearer_token"].values == ["cached-token"]
    assert requests_to(transport, "oidc.") == []


async def test_expiring_token_is_refreshed_before_use(
    tmp_path: Path, cache_token: Callable[..., Path]
) -> None:
    path = cache_token(
        access_token="cached-token", expires_in=timedelta(minutes=2), refreshable=True
    )
    (tmp_path / "config").write_text(
        f"[default]\nregion = us-west-2\n{SSO_PROFILE_KEYS}{SSO_SESSION_SECTION}"
    )

    transport = await _list_buckets()

    (oidc_request,) = requests_to(transport, "oidc.")
    assert oidc_request.destination.host == f"oidc.{SSO_REGION}.amazonaws.com"
    assert oidc_request.destination.path == "/token"
    assert "Authorization" not in oidc_request.fields
    assert isinstance(oidc_request.body, bytes)
    assert json.loads(oidc_request.body) == {
        "clientId": "client-id",
        "clientSecret": "client-secret",
        "grantType": "refresh_token",
        "refreshToken": "cached-refresh-token",
    }
    # The role credentials were fetched with the refreshed token, which was also
    # written back to the cache for other processes.
    assert signing_access_key(transport) == f"SSO.{ROLE_NAME}.{REFRESHED_ACCESS_TOKEN}"
    cached = json.loads(path.read_text())
    assert cached["accessToken"] == REFRESHED_ACCESS_TOKEN
    assert cached["refreshToken"] == REFRESHED_REFRESH_TOKEN
    assert cached["clientId"] == "client-id"


async def test_sso_profile_as_assume_role_source(
    tmp_path: Path, cache_token: Callable[..., Path]
) -> None:
    cache_token(access_token="cached-token", expires_in=timedelta(hours=8))
    (tmp_path / "config").write_text(
        "[default]\nregion = us-west-2\n"
        "role_arn = arn:aws:iam::123456789012:role/chained-role\n"
        "source_profile = sso\n"
        f"[profile sso]\n{SSO_PROFILE_KEYS}"
        f"{SSO_SESSION_SECTION}"
    )

    transport = await _list_buckets()

    # AssumeRole was signed with the SSO role's credentials, S3 with the chained
    # role's.
    (sts_request,) = requests_to(transport, "sts.")
    assert (
        f"Credential=SSO.{ROLE_NAME}.cached-token/"
        in sts_request.fields["Authorization"].values[0]
    )
    assert signing_access_key(transport) == "AssumeRole.chained-role"


async def _list_buckets() -> AsyncCredentialSourceTransport:
    transport = AsyncCredentialSourceTransport()
    client = AsyncS3Client(
        await AsyncS3Config.resolve(region="us-west-2", transport=transport)
    )
    await client.list_buckets(ListBucketsInput())
    return transport


async def _signing_access_key() -> str:
    return signing_access_key(await _list_buckets())
