#  Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
#  SPDX-License-Identifier: Apache-2.0

from collections.abc import Callable
from datetime import timedelta
from pathlib import Path

import pytest
from aws_credentials_sso import SsoConfigurationError
from aws_sdk_bedrock_runtime.aio.client import AsyncBedrockRuntimeClient
from aws_sdk_bedrock_runtime.aio.config import AsyncBedrockRuntimeConfig
from aws_sdk_bedrock_runtime.models import ListAsyncInvokesInput

from .._transports import (
    AsyncCredentialSourceTransport,
)
from ..conftest import SESSION_NAME, SSO_SESSION_SECTION
from ..test_bearer_auth import BearerAuthOnly


async def test_bearer_client_sends_the_sessions_cached_token(
    tmp_path: Path, cache_token: Callable[..., Path]
) -> None:
    cache_token(access_token="cached-token", expires_in=timedelta(hours=8))
    _write_token_profile(tmp_path)

    transport = await _list_async_invokes()

    (request,) = transport.captured_requests
    assert request.destination.host == "bedrock-runtime.us-west-2.amazonaws.com"
    assert request.fields["Authorization"].values == ["Bearer cached-token"]


async def test_bearer_client_setup_fails_with_an_undefined_session(
    tmp_path: Path,
) -> None:
    # The static keys would sign the SigV4 request, but the client builds its
    # token chain during setup and the profile names an undefined sso-session.
    (tmp_path / "config").write_text(
        "[default]\nregion = us-west-2\naws_access_key_id = AKID\n"
        "aws_secret_access_key = SECRET\nsso_session = missing\n"
    )
    transport = AsyncCredentialSourceTransport()
    client = AsyncBedrockRuntimeClient(
        await AsyncBedrockRuntimeConfig.resolve(region="us-west-2", transport=transport)
    )

    with pytest.raises(SsoConfigurationError, match="sso-session 'missing'"):
        await client.list_async_invokes(ListAsyncInvokesInput())
    assert transport.captured_requests == []

    # With a configured token the token chain isn't built, so SigV4 signs.
    client = AsyncBedrockRuntimeClient(
        await AsyncBedrockRuntimeConfig.resolve(
            region="us-west-2", transport=transport, token="t"
        )
    )
    await client.list_async_invokes(ListAsyncInvokesInput())
    (request,) = transport.captured_requests
    assert request.fields["Authorization"].values[0].startswith("AWS4-HMAC-SHA256")


def _write_token_profile(tmp_path: Path) -> None:
    (tmp_path / "config").write_text(
        f"[default]\nregion = us-west-2\nsso_session = {SESSION_NAME}\n"
        f"{SSO_SESSION_SECTION}"
    )


async def _list_async_invokes() -> AsyncCredentialSourceTransport:
    transport = AsyncCredentialSourceTransport()
    client = AsyncBedrockRuntimeClient(
        await AsyncBedrockRuntimeConfig.resolve(
            region="us-west-2",
            transport=transport,
            auth_scheme_resolver=BearerAuthOnly(),
        )
    )
    await client.list_async_invokes(ListAsyncInvokesInput())
    return transport
