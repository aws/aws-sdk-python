#  Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
#  SPDX-License-Identifier: Apache-2.0

from collections.abc import Callable
from datetime import timedelta
from pathlib import Path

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
