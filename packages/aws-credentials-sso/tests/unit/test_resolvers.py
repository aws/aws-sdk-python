#  Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
#  SPDX-License-Identifier: Apache-2.0

# pyright: reportPrivateUsage=false
import asyncio
import time
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from typing import Any
from unittest.mock import AsyncMock, MagicMock, Mock, patch

import pytest
from aws_credentials_sso import SsoCredentialsResolver
from aws_credentials_sso.aio import AsyncSsoCredentialsResolver
from aws_sdk_sso.models import (
    GetRoleCredentialsInput,
    GetRoleCredentialsOutput,
    RoleCredentials,
    UnauthorizedException,
)
from smithy_aws_core.identity import AWSCredentialsIdentity
from smithy_core.exceptions import SmithyIdentityError
from smithy_http.identity import TokenIdentity, TokenIdentityProperties

from .conftest import ACCOUNT_ID, ROLE_NAME, SSO_REGION, Mode

type Resolver = SsoCredentialsResolver | AsyncSsoCredentialsResolver
type Outcome = GetRoleCredentialsOutput | Exception

ACCESS_KEY_ID = "test-access-key"
SECRET_ACCESS_KEY = "test-secret-key"
SESSION_TOKEN = "test-session-token"


def _output(
    *, access_key_id: str = ACCESS_KEY_ID, expiration: datetime | None = None
) -> GetRoleCredentialsOutput:
    """A GetRoleCredentials response with valid credentials."""
    expiration = expiration or datetime.now(UTC) + timedelta(hours=1)
    return GetRoleCredentialsOutput(
        role_credentials=RoleCredentials(
            access_key_id=access_key_id,
            secret_access_key=SECRET_ACCESS_KEY,
            session_token=SESSION_TOKEN,
            # The service reports the expiration in epoch milliseconds.
            expiration=int(expiration.timestamp() * 1000),
        )
    )


class _FakeSSO:
    """Plays back scripted GetRoleCredentials outcomes and records each request."""

    def __init__(self, *outcomes: Outcome) -> None:
        self._outcomes = list(outcomes)
        self.requests: list[GetRoleCredentialsInput] = []

    def __call__(self, request: GetRoleCredentialsInput) -> GetRoleCredentialsOutput:
        self.requests.append(request)
        outcome = self._outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


class _FakeTokenProvider:
    """Hands out a numbered token on each call, so a test can count the calls."""

    def __init__(self) -> None:
        self.calls = 0

    def get_identity(self, *, properties: TokenIdentityProperties) -> TokenIdentity:
        self.calls += 1
        return TokenIdentity(
            token=f"token-{self.calls}", expiration=datetime(2099, 1, 1, tzinfo=UTC)
        )


def _resolver(
    mode: Mode, sso: Any = None, token_provider: Any = None, **kwargs: Any
) -> Resolver:
    """Create a resolver in the given mode, with ``sso`` standing in for SSO."""
    tokens = token_provider or _FakeTokenProvider()
    if mode == "async":
        tokens = Mock(get_identity=AsyncMock(side_effect=tokens.get_identity))
    resolver_class = (
        SsoCredentialsResolver if mode == "sync" else AsyncSsoCredentialsResolver
    )
    resolver = resolver_class(
        account_id=ACCOUNT_ID,
        role_name=ROLE_NAME,
        sso_region=SSO_REGION,
        token_provider=tokens,
        **kwargs,
    )
    if sso is not None:
        client = Mock() if mode == "sync" else AsyncMock()
        client.get_role_credentials.side_effect = sso
        resolver._client = client
    return resolver


async def _get_identity(resolver: Resolver) -> AWSCredentialsIdentity:
    if isinstance(resolver, AsyncSsoCredentialsResolver):
        return await resolver.get_identity(properties={})
    return resolver.get_identity(properties={})


async def _invalidate(resolver: Resolver) -> None:
    if isinstance(resolver, AsyncSsoCredentialsResolver):
        await resolver.invalidate()
    else:
        resolver.invalidate()


@contextmanager
def _patched_client_class(mode: Mode, sso: _FakeSSO) -> Iterator[MagicMock]:
    """Replace the SSO client class so the resolver creates a fake client."""
    target = (
        "aws_sdk_sso.client.SSOClient"
        if mode == "sync"
        else "aws_sdk_sso.aio.client.AsyncSSOClient"
    )
    with patch(target) as client_class:
        client = client_class.return_value
        mock_class = Mock if mode == "sync" else AsyncMock
        client.get_role_credentials = mock_class(side_effect=sso)
        enter = "__enter__" if mode == "sync" else "__aenter__"
        getattr(client, enter).return_value = client
        yield client_class


async def test_requests_credentials_for_configured_role(mode: Mode) -> None:
    expiration = datetime(2030, 6, 1, 12, 30, 15, tzinfo=UTC)
    sso = _FakeSSO(_output(expiration=expiration))
    resolver = _resolver(mode, sso)

    identity = await _get_identity(resolver)

    request = sso.requests[0]
    assert request.account_id == ACCOUNT_ID
    assert request.role_name == ROLE_NAME
    assert request.access_token == "token-1"
    assert identity.access_key_id == ACCESS_KEY_ID
    assert identity.secret_access_key == SECRET_ACCESS_KEY
    assert identity.session_token == SESSION_TOKEN
    assert identity.expiration == expiration
    assert identity.account_id == ACCOUNT_ID


@pytest.mark.parametrize(
    "output",
    [
        GetRoleCredentialsOutput(),
        GetRoleCredentialsOutput(role_credentials=RoleCredentials(expiration=0)),
        GetRoleCredentialsOutput(
            role_credentials=RoleCredentials(
                access_key_id=ACCESS_KEY_ID,
                secret_access_key=SECRET_ACCESS_KEY,
                session_token=SESSION_TOKEN,
                # A missing expiration deserializes to 0, which must not become
                # credentials that expired in 1970.
                expiration=0,
            )
        ),
    ],
    ids=["no-credentials", "no-keys", "no-expiration"],
)
async def test_response_without_credentials_raises(
    output: GetRoleCredentialsOutput,
) -> None:
    resolver = _resolver("sync", _FakeSSO(output))

    with pytest.raises(SmithyIdentityError, match="did not contain complete"):
        await _get_identity(resolver)


async def test_service_errors_are_raised(mode: Mode) -> None:
    resolver = _resolver(mode, _FakeSSO(UnauthorizedException(message="denied")))

    with pytest.raises(UnauthorizedException):
        await _get_identity(resolver)


@pytest.mark.parametrize(
    ("expires_in", "expected_sso_calls"),
    [(timedelta(hours=1), 1), (timedelta(hours=-1), 2)],
    ids=["valid-credentials-cached", "expired-credentials-refreshed"],
)
async def test_caches_credentials_until_expired(
    mode: Mode, expires_in: timedelta, expected_sso_calls: int
) -> None:
    expiration = datetime.now(UTC) + expires_in
    sso = _FakeSSO(_output(expiration=expiration), _output(expiration=expiration))
    tokens = _FakeTokenProvider()
    resolver = _resolver(mode, sso, tokens)

    await _get_identity(resolver)
    await _get_identity(resolver)

    assert len(sso.requests) == expected_sso_calls
    # The token is fetched for every GetRoleCredentials call, never cached here.
    assert [r.access_token for r in sso.requests] == [
        f"token-{n}" for n in range(1, expected_sso_calls + 1)
    ]


async def test_invalidate_forces_refresh(mode: Mode) -> None:
    sso = _FakeSSO(
        _output(access_key_id="test-access-key-1"),
        _output(access_key_id="test-access-key-2"),
    )
    resolver = _resolver(mode, sso)

    await _get_identity(resolver)
    await _invalidate(resolver)
    identity = await _get_identity(resolver)

    assert identity.access_key_id == "test-access-key-2"
    assert len(sso.requests) == 2


async def test_closes_sso_client_it_creates(mode: Mode) -> None:
    sso = _FakeSSO(_output())
    resolver = _resolver(mode)

    with _patched_client_class(mode, sso) as client_class:
        await _get_identity(resolver)

    exit_method = "__exit__" if mode == "sync" else "__aexit__"
    getattr(client_class.return_value, exit_method).assert_called_once()
    config = client_class.call_args.kwargs["config"]
    # The client calls the SSO region, whatever the general region is.
    assert config.region == SSO_REGION

    # The fake client didn't close the real transport the config created.
    if mode == "sync":
        config.transport.close()
    else:
        await config.transport.close()


async def test_reuses_sso_client_for_callers_http_client(mode: Mode) -> None:
    http_client = Mock()
    # The first credentials are already expired, so the second call refreshes them
    # and shows the same client is reused across refreshes.
    sso = _FakeSSO(_output(expiration=datetime.now(UTC)), _output())
    resolver = _resolver(mode, http_client=http_client)

    with _patched_client_class(mode, sso) as client_class:
        await _get_identity(resolver)
        await _get_identity(resolver)

    # The client is created once and never closed, since that would close the
    # caller's HTTP client.
    client_class.assert_called_once()
    exit_method = "__exit__" if mode == "sync" else "__aexit__"
    getattr(client_class.return_value, exit_method).assert_not_called()
    assert client_class.call_args.kwargs["config"].transport is http_client


def test_returns_cached_credentials_when_invalidated_concurrently() -> None:
    resolver = _resolver("sync")
    assert isinstance(resolver, SsoCredentialsResolver)

    class InvalidatedWhileChecked(AWSCredentialsIdentity):
        @property
        def is_expired(self) -> bool:
            # Another thread invalidates the cache while this thread checks it.
            resolver._credentials = None
            return False

    cached = InvalidatedWhileChecked(
        access_key_id=ACCESS_KEY_ID, secret_access_key=SECRET_ACCESS_KEY
    )
    resolver._credentials = cached

    assert resolver.get_identity(properties={}) is cached


def test_concurrent_threads_share_one_refresh() -> None:
    fake_sso = _FakeSSO(_output())

    def slow_sso(request: GetRoleCredentialsInput) -> GetRoleCredentialsOutput:
        time.sleep(0.05)  # Keep the refresh in flight while other threads arrive.
        return fake_sso(request)

    resolver = _resolver("sync", slow_sso)
    assert isinstance(resolver, SsoCredentialsResolver)
    with ThreadPoolExecutor(max_workers=10) as pool:
        futures = [pool.submit(resolver.get_identity, properties={}) for _ in range(10)]
    identities = [future.result() for future in futures]

    assert len(fake_sso.requests) == 1
    assert all(identity is identities[0] for identity in identities)


async def test_concurrent_tasks_share_one_refresh() -> None:
    fake_sso = _FakeSSO(_output())

    async def slow_sso(request: GetRoleCredentialsInput) -> GetRoleCredentialsOutput:
        await asyncio.sleep(0.05)  # Keep the refresh in flight while others arrive.
        return fake_sso(request)

    resolver = _resolver("async", slow_sso)

    identities = await asyncio.gather(*(_get_identity(resolver) for _ in range(10)))

    assert len(fake_sso.requests) == 1
    assert all(identity is identities[0] for identity in identities)
