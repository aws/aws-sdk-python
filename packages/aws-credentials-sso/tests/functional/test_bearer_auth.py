#  Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
#  SPDX-License-Identifier: Apache-2.0

from collections.abc import Callable
from datetime import timedelta
from pathlib import Path
from typing import Any

from aws_sdk_bedrock_runtime.client import BedrockRuntimeClient
from aws_sdk_bedrock_runtime.config import BedrockRuntimeConfig
from aws_sdk_bedrock_runtime.models import ListAsyncInvokesInput
from smithy_core.auth import AuthOption, AuthParams
from smithy_core.interfaces.auth import AuthOption as AuthOptionProtocol
from smithy_core.shapes import ShapeID

from ._transports import CredentialSourceTransport
from .conftest import SESSION_NAME, SSO_SESSION_SECTION


class BearerAuthOnly:
    """Selects bearer auth, which Bedrock Runtime only tries after SigV4."""

    def resolve_auth_scheme(
        self, auth_parameters: AuthParams[Any, Any]
    ) -> list[AuthOptionProtocol]:
        return [
            AuthOption(
                scheme_id=ShapeID("smithy.api#httpBearerAuth"),
                identity_properties={},  # type: ignore[arg-type]
                signer_properties={},  # type: ignore[arg-type]
            )
        ]


def test_bearer_client_sends_the_sessions_cached_token(
    tmp_path: Path, cache_token: Callable[..., Path]
) -> None:
    cache_token(access_token="cached-token", expires_in=timedelta(hours=8))
    _write_token_profile(tmp_path)

    transport = _list_async_invokes()

    (request,) = transport.captured_requests
    assert request.destination.host == "bedrock-runtime.us-west-2.amazonaws.com"
    assert request.fields["Authorization"].values == ["Bearer cached-token"]


def _write_token_profile(tmp_path: Path) -> None:
    (tmp_path / "config").write_text(
        f"[default]\nregion = us-west-2\nsso_session = {SESSION_NAME}\n"
        f"{SSO_SESSION_SECTION}"
    )


def _list_async_invokes() -> CredentialSourceTransport:
    transport = CredentialSourceTransport()
    client = BedrockRuntimeClient(
        BedrockRuntimeConfig.resolve(
            region="us-west-2",
            transport=transport,
            auth_scheme_resolver=BearerAuthOnly(),
        )
    )
    client.list_async_invokes(ListAsyncInvokesInput())
    return transport
