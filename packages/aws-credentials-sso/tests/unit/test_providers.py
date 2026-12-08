#  Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
#  SPDX-License-Identifier: Apache-2.0

# pyright: reportPrivateUsage=false
import json
import traceback
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from io import BytesIO
from pathlib import Path

from typing import Any

import pytest
from aws_credentials_sso import (
    ProfileSsoSessionProvider,
    SsoConfigurationError,
    SsoCredentialsResolver,
    SsoTokenResolver,
)
from aws_credentials_sso.aio import (
    AsyncProfileSsoSessionProvider,
    AsyncSsoCredentialsResolver,
    AsyncSsoTokenResolver,
)
from aws_credentials_sso._config import CREDENTIALS_FEATURE_IDS
from smithy_aws_core.aio.identity import AsyncIdentityChain
from smithy_aws_core.aio.identity.chain.provider import AsyncChainSetup
from smithy_aws_core.business_metrics import AwsFeatureId
from smithy_aws_core.config.merged_config import MergedConfig
from smithy_aws_core.identity import AWSCredentialsIdentity
from smithy_aws_core.identity.chain.provider import ChainSetup
from smithy_aws_core.identity.chain.resolver import IdentityChain
from smithy_core.exceptions import SmithyIdentityError
from smithy_core.interfaces.identity import Identity
from smithy_http.aio.testing import AsyncMockHTTPClient
from smithy_http.identity import TokenIdentity
from smithy_http.testing import MockHTTPClient

from .conftest import (
    ACCOUNT_ID,
    ROLE_NAME,
    SESSION_NAME,
    SSO_REGION,
    START_URL,
    Mode,
)

type Resolver = SsoCredentialsResolver | AsyncSsoCredentialsResolver

VALID_PROFILE = {
    "sso_session": SESSION_NAME,
    "sso_account_id": ACCOUNT_ID,
    "sso_role_name": ROLE_NAME,
    "region": "eu-west-1",
}
VALID_SESSION = {"sso_region": SSO_REGION, "sso_start_url": START_URL}


type Provider = ProfileSsoSessionProvider | AsyncProfileSsoSessionProvider
type TokenProvider = SsoTokenResolver | AsyncSsoTokenResolver


async def _setup(
    mode: Mode,
    *,
    config_file: MergedConfig | None,
    profile_name: str | None,
    identity_type: type[Identity] = AWSCredentialsIdentity,
    http_client: Any = None,
) -> tuple[Provider, ChainSetup | AsyncChainSetup]:
    """Run the SSO provider's setup for an identity type; return it and the setup."""
    if mode == "sync":
        sync_setup = ChainSetup(
            config_file=config_file, profile_name=profile_name, http_client=http_client
        )
        provider = ProfileSsoSessionProvider()
        sync_setup.set_current_provider(provider)
        provider.setup(identity_type, sync_setup)
        return provider, sync_setup

    async_setup = AsyncChainSetup(
        config_file=config_file, profile_name=profile_name, http_client=http_client
    )
    async_provider = AsyncProfileSsoSessionProvider()
    async_setup.set_current_provider(async_provider)
    await async_provider.setup(identity_type, async_setup)
    return async_provider, async_setup


def _added_resolver(mode: Mode, setup: ChainSetup | AsyncChainSetup) -> Resolver:
    """Return the single terminal credentials resolver the provider added."""
    assert setup.terminal
    assert len(setup.resolvers) == 1
    resolver = setup.resolvers[0].resolver
    expected_class = (
        SsoCredentialsResolver if mode == "sync" else AsyncSsoCredentialsResolver
    )
    assert isinstance(resolver, expected_class)
    return resolver


def _added_token_resolver(
    mode: Mode, setup: ChainSetup | AsyncChainSetup
) -> TokenProvider:
    """Return the single terminal token provider the provider added."""
    assert setup.terminal
    assert len(setup.resolvers) == 1
    resolver = setup.resolvers[0].resolver
    expected_class = SsoTokenResolver if mode == "sync" else AsyncSsoTokenResolver
    assert isinstance(resolver, expected_class)
    return resolver


async def test_provider_name_and_ordering(mode: Mode) -> None:
    provider = (
        ProfileSsoSessionProvider()
        if mode == "sync"
        else AsyncProfileSsoSessionProvider()
    )

    assert provider.name == "ProfileSsoSession"
    assert provider.ordering.slot.canonical_name == "ProfileSsoSession"


async def test_adds_resolver_for_sso_profile(
    mode: Mode, merged_config: Callable[..., MergedConfig]
) -> None:
    config_file = merged_config({"dev": VALID_PROFILE}, {SESSION_NAME: VALID_SESSION})
    http_client = MockHTTPClient() if mode == "sync" else AsyncMockHTTPClient()

    provider, setup = await _setup(
        mode, config_file=config_file, profile_name="dev", http_client=http_client
    )

    resolver = _added_resolver(mode, setup)
    assert resolver._account_id == ACCOUNT_ID
    assert resolver._role_name == ROLE_NAME
    # The SSO region, not the profile's region, is the one the clients call.
    assert resolver._sso_region == SSO_REGION
    assert resolver._http_client is http_client
    token_provider = resolver._token_provider
    expected_class = SsoTokenResolver if mode == "sync" else AsyncSsoTokenResolver
    assert isinstance(token_provider, expected_class)
    assert token_provider._sso_session_name == SESSION_NAME
    assert token_provider._sso_region == SSO_REGION
    assert token_provider._http_client is http_client
    # Credentials from an SSO profile record the profile and SSO features.
    assert provider.feature_ids == CREDENTIALS_FEATURE_IDS
    assert setup.resolvers[0].feature_ids == CREDENTIALS_FEATURE_IDS
    assert CREDENTIALS_FEATURE_IDS == (
        AwsFeatureId.CREDENTIALS_PROFILE_SSO,
        AwsFeatureId.CREDENTIALS_SSO,
    )


@pytest.mark.parametrize(
    ("profile_name", "config_file_present"),
    [
        pytest.param("dev", False, id="no-config-file"),
        pytest.param(None, True, id="no-profile"),
        pytest.param("plain", True, id="non-sso-profile"),
        pytest.param("legacy", True, id="legacy-sso-profile"),
        pytest.param("token-only", True, id="session-without-account-or-role"),
    ],
)
async def test_skips_when_profile_is_not_sso(
    mode: Mode,
    merged_config: Callable[..., MergedConfig],
    profile_name: str | None,
    config_file_present: bool,
) -> None:
    config_file = (
        merged_config(
            {
                "plain": {"region": "us-west-2"},
                "legacy": {
                    "sso_account_id": ACCOUNT_ID,
                    "sso_role_name": ROLE_NAME,
                    **VALID_SESSION,
                },
                "token-only": {"sso_session": SESSION_NAME},
            },
            {SESSION_NAME: VALID_SESSION},
        )
        if config_file_present
        else None
    )

    _, setup = await _setup(mode, config_file=config_file, profile_name=profile_name)

    assert setup.resolvers == ()
    assert not setup.terminal


async def test_invalid_sso_profile_raises_during_setup(
    mode: Mode, merged_config: Callable[..., MergedConfig]
) -> None:
    config_file = merged_config({"dev": {**VALID_PROFILE, "sso_session": "missing"}})

    with pytest.raises(SsoConfigurationError, match="sso-session 'missing'"):
        await _setup(mode, config_file=config_file, profile_name="dev")


@pytest.mark.parametrize(
    "profile",
    [
        pytest.param({"sso_session": SESSION_NAME}, id="session-only"),
        pytest.param(VALID_PROFILE, id="credentials-profile"),
    ],
)
async def test_adds_token_provider_for_token_identity(
    mode: Mode, merged_config: Callable[..., MergedConfig], profile: dict[str, str]
) -> None:
    # A token chain needs only the sso-session; account and role are for
    # credentials.
    config_file = merged_config({"dev": profile}, {SESSION_NAME: VALID_SESSION})
    http_client = MockHTTPClient() if mode == "sync" else AsyncMockHTTPClient()

    provider, setup = await _setup(
        mode,
        config_file=config_file,
        profile_name="dev",
        identity_type=TokenIdentity,
        http_client=http_client,
    )

    token_provider = _added_token_resolver(mode, setup)
    assert token_provider._sso_session_name == SESSION_NAME
    assert token_provider._sso_region == SSO_REGION
    assert token_provider._http_client is http_client
    # A bearer token records no business-metrics feature.
    assert provider.feature_ids == ()
    assert setup.resolvers[0].feature_ids == ()


@pytest.mark.parametrize(
    ("profile_name", "config_file_present"),
    [
        pytest.param("dev", False, id="no-config-file"),
        pytest.param(None, True, id="no-profile"),
        pytest.param("plain", True, id="non-sso-profile"),
        pytest.param("legacy", True, id="legacy-sso-profile"),
    ],
)
async def test_token_identity_skips_profiles_without_a_session(
    mode: Mode,
    merged_config: Callable[..., MergedConfig],
    profile_name: str | None,
    config_file_present: bool,
) -> None:
    config_file = (
        merged_config(
            {
                "plain": {"region": "us-west-2"},
                "legacy": {
                    "sso_account_id": ACCOUNT_ID,
                    "sso_role_name": ROLE_NAME,
                    **VALID_SESSION,
                },
            },
            {SESSION_NAME: VALID_SESSION},
        )
        if config_file_present
        else None
    )

    _, setup = await _setup(
        mode,
        config_file=config_file,
        profile_name=profile_name,
        identity_type=TokenIdentity,
    )

    assert setup.resolvers == ()
    assert not setup.terminal


@pytest.mark.parametrize(
    ("sessions", "message"),
    [
        pytest.param({}, f"sso-session '{SESSION_NAME}' is not defined", id="missing"),
        pytest.param(
            {SESSION_NAME: {"sso_region": SSO_REGION}},
            "must set both 'sso_region' and 'sso_start_url'",
            id="incomplete",
        ),
    ],
)
async def test_token_identity_with_invalid_session_raises_when_resolved(
    mode: Mode,
    merged_config: Callable[..., MergedConfig],
    sessions: dict[str, dict[str, str]],
    message: str,
) -> None:
    # Setup succeeds, so a client that builds a token chain but signs with
    # credentials from elsewhere isn't broken; the error surfaces on use.
    config_file = merged_config({"dev": {"sso_session": SESSION_NAME}}, sessions)

    _, setup = await _setup(
        mode, config_file=config_file, profile_name="dev", identity_type=TokenIdentity
    )

    assert setup.terminal
    (added,) = setup.resolvers
    errors: list[SsoConfigurationError] = []
    for _ in range(2):
        with pytest.raises(SsoConfigurationError, match=message) as raised:
            if mode == "sync":
                added.resolver.get_identity(properties={})
            else:
                await added.resolver.get_identity(properties={})
        errors.append(raised.value)

    # Each call raises a new error, so the traceback doesn't grow across calls.
    first, second = errors
    assert first is not second
    assert len(traceback.extract_tb(first.__traceback__)) == len(
        traceback.extract_tb(second.__traceback__)
    )


async def test_static_keys_with_a_dangling_session_resolve_credentials(
    mode: Mode, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config = tmp_path / "config"
    config.write_text(
        "[default]\naws_access_key_id = AKID\naws_secret_access_key = SECRET\n"
        "sso_session = missing\n"
    )
    monkeypatch.setenv("AWS_CONFIG_FILE", str(config))

    if mode == "sync":
        credentials = IdentityChain.create(AWSCredentialsIdentity).get_identity(
            properties={}
        )
        token_chain = IdentityChain.create(TokenIdentity)
        with pytest.raises(SsoConfigurationError, match="sso-session 'missing'"):
            token_chain.get_identity(properties={})
    else:
        chain = await AsyncIdentityChain.create(AWSCredentialsIdentity)
        credentials = await chain.get_identity(properties={})
        async_token_chain = await AsyncIdentityChain.create(TokenIdentity)
        with pytest.raises(SsoConfigurationError, match="sso-session 'missing'"):
            await async_token_chain.get_identity(properties={})

    assert credentials.access_key_id == "AKID"


async def test_feature_ids_follow_the_identity_type(
    mode: Mode, merged_config: Callable[..., MergedConfig]
) -> None:
    # The chain reads feature_ids when a resolver is added, and a provider
    # instance is created per chain, so setup sets it for the identity type.
    provider = (
        ProfileSsoSessionProvider()
        if mode == "sync"
        else AsyncProfileSsoSessionProvider()
    )
    assert provider.feature_ids == ()

    for identity_type, expected in (
        (AWSCredentialsIdentity, CREDENTIALS_FEATURE_IDS),
        (TokenIdentity, ()),
        (AWSCredentialsIdentity, CREDENTIALS_FEATURE_IDS),
    ):
        if isinstance(provider, ProfileSsoSessionProvider):
            provider.setup(identity_type, ChainSetup())
        else:
            await provider.setup(identity_type, AsyncChainSetup())
        assert provider.feature_ids == expected


async def test_ignores_other_identity_types(
    mode: Mode, merged_config: Callable[..., MergedConfig]
) -> None:
    class OtherIdentity(Identity):
        pass

    config_file = merged_config({"dev": VALID_PROFILE}, {SESSION_NAME: VALID_SESSION})

    _, setup = await _setup(
        mode, config_file=config_file, profile_name="dev", identity_type=OtherIdentity
    )

    assert setup.resolvers == ()
    assert not setup.terminal


def _write_config(path: Path, profile: str) -> None:
    path.write_text(
        f"[default]\n{profile}\n"
        f"[sso-session {SESSION_NAME}]\nsso_region = {SSO_REGION}\n"
        f"sso_start_url = {START_URL}\n"
    )


async def test_default_token_chain_returns_cached_token_without_a_call(
    mode: Mode,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    write_cached_token: Callable[..., Path],
) -> None:
    # Default token chain: a profile that names an sso-session
    # (and nothing else) resolves the session's cached token.
    config = tmp_path / "config"
    _write_config(config, f"sso_session = {SESSION_NAME}")
    monkeypatch.setenv("AWS_CONFIG_FILE", str(config))
    expires_at = (datetime.now(UTC) + timedelta(hours=8)).strftime("%Y-%m-%dT%H:%M:%SZ")
    write_cached_token({"accessToken": "cached-access-token", "expiresAt": expires_at})
    features: dict[str, Any] = {}

    if mode == "sync":
        http_client = MockHTTPClient()
        identity = IdentityChain.create(
            TokenIdentity, http_client=http_client
        ).get_identity(properties={"_feature_ids": features})
    else:
        http_client = AsyncMockHTTPClient()
        chain = await AsyncIdentityChain.create(TokenIdentity, http_client=http_client)
        identity = await chain.get_identity(properties={"_feature_ids": features})

    assert isinstance(identity, TokenIdentity)
    assert identity.token == "cached-access-token"
    assert identity.expiration is not None
    assert not identity.is_expired
    assert http_client.call_count == 0
    assert features == {}


async def test_default_token_chain_moves_on_without_a_session(
    mode: Mode, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A legacy SSO profile has no sso-session, so the token chain has no SSO
    # member and fails like any chain with no source.
    config = tmp_path / "config"
    _write_config(
        config,
        f"sso_account_id = {ACCOUNT_ID}\nsso_role_name = {ROLE_NAME}\n"
        f"sso_region = {SSO_REGION}\nsso_start_url = {START_URL}",
    )
    monkeypatch.setenv("AWS_CONFIG_FILE", str(config))

    with pytest.raises(SmithyIdentityError):
        if mode == "sync":
            IdentityChain.create(TokenIdentity).get_identity(properties={})
        else:
            chain = await AsyncIdentityChain.create(TokenIdentity)
            await chain.get_identity(properties={})


_ROLE_CREDENTIALS_RESPONSE = json.dumps(
    {
        "roleCredentials": {
            "accessKeyId": "sso-access-key",
            "secretAccessKey": "sso-secret-key",
            "sessionToken": "sso-session-token",
            "expiration": 4070908800000,
        }
    }
).encode()


async def test_default_chain_sends_unsigned_request_with_cached_token(
    mode: Mode,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    write_cached_token: Callable[..., Path],
) -> None:
    # Only an SSO profile is configured, with a valid token in the cache.
    config = tmp_path / "config"
    config.write_text(
        f"[default]\nsso_session = {SESSION_NAME}\nsso_account_id = {ACCOUNT_ID}\n"
        f"sso_role_name = {ROLE_NAME}\nregion = eu-west-1\n"
        f"[sso-session {SESSION_NAME}]\nsso_region = {SSO_REGION}\n"
        f"sso_start_url = {START_URL}\n"
    )
    monkeypatch.setenv("AWS_CONFIG_FILE", str(config))
    expires_at = (datetime.now(UTC) + timedelta(hours=8)).strftime("%Y-%m-%dT%H:%M:%SZ")
    write_cached_token({"accessToken": "cached-access-token", "expiresAt": expires_at})
    features: dict[str, Any] = {}

    # The real generated SSO client sends the request through a mock transport.
    if mode == "sync":
        http_client = MockHTTPClient()
        http_client.add_response(
            headers=[("content-type", "application/json")],
            body=_ROLE_CREDENTIALS_RESPONSE,
        )
        identity = IdentityChain.create(
            AWSCredentialsIdentity, http_client=http_client
        ).get_identity(properties={"_feature_ids": features})
    else:
        http_client = AsyncMockHTTPClient()
        http_client.add_response(
            headers=[("content-type", "application/json")],
            body=_ROLE_CREDENTIALS_RESPONSE,
        )
        chain = await AsyncIdentityChain.create(
            AWSCredentialsIdentity, http_client=http_client
        )
        identity = await chain.get_identity(properties={"_feature_ids": features})

    # The call records the profile and SSO credentials features (r and s).
    assert list(features) == list(CREDENTIALS_FEATURE_IDS)
    assert identity.access_key_id == "sso-access-key"
    assert identity.secret_access_key == "sso-secret-key"
    assert identity.session_token == "sso-session-token"
    assert identity.expiration == datetime(2099, 1, 1, tzinfo=UTC)
    assert identity.account_id == ACCOUNT_ID
    assert http_client.call_count == 1
    request = http_client.captured_requests[0]
    # GetRoleCredentials authenticates with the token header, not a signature.
    assert request.destination.host == f"portal.sso.{SSO_REGION}.amazonaws.com"
    assert request.destination.path == "/federation/credentials"
    assert "Authorization" not in request.fields
    assert request.fields["x-amz-sso_bearer_token"].values == ["cached-access-token"]
    assert request.destination.query is not None
    assert f"account_id={ACCOUNT_ID}" in request.destination.query
    assert f"role_name={ROLE_NAME}" in request.destination.query
    assert isinstance(request.body, BytesIO)
