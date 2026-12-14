#  Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
#  SPDX-License-Identifier: Apache-2.0

# pyright: reportPrivateUsage=false
import asyncio
import json
import logging
import os
import stat
import time
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, MagicMock, Mock, patch

import pytest
from aws_credentials_sso import (
    ExpiredSsoTokenError,
    SsoTokenError,
    SsoTokenResolver,
)
from aws_credentials_sso._token import SsoToken, token_cache_path
from aws_credentials_sso.aio import AsyncSsoTokenResolver
from aws_sdk_sso_oidc.models import (
    CreateTokenInput,
    CreateTokenOutput,
    InvalidGrantException,
)
from smithy_core.aio.interfaces.identity import AsyncIdentityResolver
from smithy_core.interfaces.identity import IdentityResolver
from smithy_http.aio.aiohttp import AIOHTTPClient
from smithy_http.identity import TokenIdentity

from .conftest import NOW, SESSION_NAME, SSO_REGION, Mode

type Provider = SsoTokenResolver | AsyncSsoTokenResolver
type Outcome = CreateTokenOutput | Exception

FULL_TOKEN = {
    "startUrl": "https://d-123.awsapps.com/start",
    "region": "us-west-2",
    "accessToken": "cachedtoken",
    "expiresAt": "2021-12-25T21:30:00Z",
    "clientId": "clientid",
    "clientSecret": "YSBzZWNyZXQ=",
    "registrationExpiresAt": "2022-12-25T13:30:00Z",
    "refreshToken": "cachedrefreshtoken",
}
REFRESHABLE_EXPIRED_TOKEN = {**FULL_TOKEN, "expiresAt": "2021-12-25T13:00:00Z"}
REFRESH_RESPONSE = CreateTokenOutput(
    token_type="Bearer",
    access_token="newtoken",
    expires_in=28800,
    refresh_token="newrefreshtoken",
)


class _FakeOIDC:
    """Plays back scripted CreateToken outcomes and records each request."""

    def __init__(self, *outcomes: Outcome) -> None:
        self._outcomes = list(outcomes)
        self.requests: list[CreateTokenInput] = []

    def __call__(self, request: CreateTokenInput) -> CreateTokenOutput:
        self.requests.append(request)
        outcome = self._outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


def _provider(mode: Mode, oidc: Any = None, **kwargs: Any) -> Provider:
    """Create a provider in the given mode, with ``oidc`` standing in for SSO OIDC."""
    provider_class = SsoTokenResolver if mode == "sync" else AsyncSsoTokenResolver
    provider = provider_class(
        sso_session_name=SESSION_NAME, sso_region=SSO_REGION, **kwargs
    )
    if oidc is not None:
        client = Mock() if mode == "sync" else AsyncMock()
        client.create_token.side_effect = oidc
        provider._client = client
    return provider


async def _get_token(provider: Provider) -> TokenIdentity:
    if isinstance(provider, AsyncSsoTokenResolver):
        return await provider.get_identity(properties={})
    return provider.get_identity(properties={})


@contextmanager
def _patched_client_class(mode: Mode, oidc: _FakeOIDC) -> Iterator[MagicMock]:
    """Replace the SSO OIDC client class so the provider creates a fake client."""
    target = (
        "aws_sdk_sso_oidc.client.SSOOIDCClient"
        if mode == "sync"
        else "aws_sdk_sso_oidc.aio.client.AsyncSSOOIDCClient"
    )
    with patch(target) as client_class:
        client = client_class.return_value
        mock_class = Mock if mode == "sync" else AsyncMock
        client.create_token = mock_class(side_effect=oidc)
        enter = "__enter__" if mode == "sync" else "__aenter__"
        getattr(client, enter).return_value = client
        yield client_class


def _cached(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


@pytest.mark.parametrize(
    ("session_name", "expected"),
    [
        ("admin", "d033e22ae348aeb5660fc2140aec35850c4da997.json"),
        ("dev-scopes", "75e4d41276d8bd17f85986fc6cccef29fd725ce3.json"),
    ],
)
def test_token_cache_path_hashes_session_name(
    tmp_path: Path, session_name: str, expected: str
) -> None:
    path = token_cache_path(session_name)

    assert path == tmp_path / ".aws" / "sso" / "cache" / expected


def test_token_repr_hides_secrets() -> None:
    token = SsoToken(
        token="access-secret",
        expiration=NOW,
        refresh_token="refresh-secret",
        client_id="clientid",
        client_secret="client-secret",
    )

    rendered = f"{token!r} {token}"

    assert "access-secret" not in rendered
    assert "refresh-secret" not in rendered
    assert "client-secret" not in rendered
    assert "clientid" in rendered


@pytest.mark.usefixtures("frozen_now")
def test_token_is_a_token_identity() -> None:
    # The resolver's cache record is a TokenIdentity, so it must carry the
    # expiration the identity contract defines.
    token = SsoToken(token="access-secret", expiration=NOW + timedelta(hours=1))

    assert isinstance(token, TokenIdentity)
    assert token.expiration == NOW + timedelta(hours=1)
    assert token.is_expired is False


def test_token_requires_an_expiration() -> None:
    # TokenIdentity allows a token that never expires; a cached SSO token can't be
    # one, since the refresh logic counts on the expiration.
    with pytest.raises(ValueError, match="expiration"):
        SsoToken(token="access-secret")


def test_naive_expiration_is_read_as_utc() -> None:
    # Identity.__post_init__ normalizes the expiration, as for any identity.
    token = SsoToken(token="access-secret", expiration=NOW.replace(tzinfo=None))

    assert token.expiration == NOW


@pytest.mark.usefixtures("frozen_now")
async def test_returned_identity_holds_only_the_access_token(
    mode: Mode, write_cached_token: Callable[..., Path]
) -> None:
    # The refresh token and the client secret stay inside the resolver.
    write_cached_token(FULL_TOKEN)
    provider = _provider(mode, _FakeOIDC())

    token = await _get_token(provider)

    assert type(token) is TokenIdentity
    assert token == TokenIdentity(
        token="cachedtoken", expiration=datetime(2021, 12, 25, 21, 30, tzinfo=UTC)
    )


def test_provider_is_a_token_identity_resolver(mode: Mode) -> None:
    # The provider is the SSO member of the default token identity chain and the
    # chain only takes resolvers of the chain's identity type.
    provider = _provider(mode)
    expected_class = IdentityResolver if mode == "sync" else AsyncIdentityResolver

    # The resolver protocols aren't runtime-checkable, so look at the bases.
    assert expected_class in type(provider).__mro__


@pytest.mark.usefixtures("frozen_now")
async def test_invalidate_is_a_no_op(
    mode: Mode, write_cached_token: Callable[..., Path]
) -> None:
    # Nothing from the cache is kept on the resolver, so the next call reads the
    # cache again.
    write_cached_token(FULL_TOKEN)
    provider = _provider(mode, _FakeOIDC())

    first = await _get_token(provider)
    if isinstance(provider, AsyncSsoTokenResolver):
        await provider.invalidate()
    else:
        provider.invalidate()
    second = await _get_token(provider)

    assert first.token == second.token == "cachedtoken"


# ---------------------------------------------------------------------------
# Cached token variation cases
# ---------------------------------------------------------------------------


@pytest.mark.usefixtures("frozen_now")
@pytest.mark.parametrize(
    ("cached_token", "expected_token", "expected_expiration"),
    [
        pytest.param(FULL_TOKEN, "cachedtoken", "2021-12-25T21:30:00Z", id="full"),
        pytest.param(
            {"accessToken": "cachedtoken", "expiresAt": "2021-12-25T21:30:00Z"},
            "cachedtoken",
            "2021-12-25T21:30:00Z",
            id="minimal",
        ),
    ],
)
async def test_valid_cached_token_is_returned_without_refresh(
    mode: Mode,
    write_cached_token: Callable[..., Path],
    cached_token: dict[str, str],
    expected_token: str,
    expected_expiration: str,
) -> None:
    write_cached_token(cached_token)
    oidc = _FakeOIDC()
    provider = _provider(mode, oidc)

    token = await _get_token(provider)

    assert token.token == expected_token
    assert token.expiration == datetime.fromisoformat(expected_expiration)
    assert oidc.requests == []


@pytest.mark.usefixtures("frozen_now")
@pytest.mark.parametrize(
    ("cached_token", "expected_error", "match"),
    [
        pytest.param(
            {"accessToken": "cachedtoken", "expiresAt": "2021-12-25T13:00:00Z"},
            ExpiredSsoTokenError,
            "has expired",
            id="minimal-expired",
        ),
        pytest.param(
            {"accessToken": "cachedtoken"},
            SsoTokenError,
            "'expiresAt' is missing",
            id="missing-expires-at",
        ),
        pytest.param(
            {"expiresAt": "2021-12-25T13:00:00Z"},
            SsoTokenError,
            "'accessToken' is missing",
            id="missing-access-token",
        ),
        pytest.param(
            {
                **REFRESHABLE_EXPIRED_TOKEN,
                "expiresAt": "2021-10-25T13:00:00Z",
                "registrationExpiresAt": "2021-11-25T13:30:00Z",
            },
            ExpiredSsoTokenError,
            "has expired",
            id="expired-token-and-expired-registration",
        ),
        pytest.param(
            {"accessToken": "cachedtoken", "expiresAt": "not a timestamp"},
            SsoTokenError,
            "is invalid",
            id="malformed-expires-at",
        ),
        pytest.param("not json", SsoTokenError, "could not be read", id="not-json"),
        pytest.param("[]", SsoTokenError, "must be a JSON object", id="not-an-object"),
    ],
)
async def test_unusable_cached_token_raises(
    mode: Mode,
    write_cached_token: Callable[..., Path],
    cached_token: dict[str, str] | str,
    expected_error: type[Exception],
    match: str,
) -> None:
    write_cached_token(cached_token)
    oidc = _FakeOIDC()
    provider = _provider(mode, oidc)

    with pytest.raises(expected_error, match=match):
        await _get_token(provider)

    assert oidc.requests == []


async def test_missing_cached_token_raises(mode: Mode) -> None:
    provider = _provider(mode, _FakeOIDC())

    with pytest.raises(SsoTokenError, match="aws sso login --sso-session admin"):
        await _get_token(provider)


@pytest.mark.usefixtures("frozen_now")
@pytest.mark.parametrize(
    ("refresh_response", "expected_writeback"),
    [
        pytest.param(
            REFRESH_RESPONSE,
            {
                **FULL_TOKEN,
                "accessToken": "newtoken",
                "refreshToken": "newrefreshtoken",
            },
            id="with-new-refresh-token",
        ),
        pytest.param(
            CreateTokenOutput(
                token_type="Bearer", access_token="newtoken", expires_in=28800
            ),
            {
                key: value
                for key, value in {**FULL_TOKEN, "accessToken": "newtoken"}.items()
                if key != "refreshToken"
            },
            id="without-new-refresh-token",
        ),
    ],
)
async def test_expired_token_is_refreshed_and_written_back(
    mode: Mode,
    write_cached_token: Callable[..., Path],
    refresh_response: CreateTokenOutput,
    expected_writeback: dict[str, str],
) -> None:
    path = write_cached_token(REFRESHABLE_EXPIRED_TOKEN)
    oidc = _FakeOIDC(refresh_response)
    provider = _provider(mode, oidc)

    token = await _get_token(provider)

    request = oidc.requests[0]
    assert request.client_id == "clientid"
    assert request.client_secret == "YSBzZWNyZXQ="
    assert request.refresh_token == "cachedrefreshtoken"
    assert request.grant_type == "refresh_token"
    assert token.token == "newtoken"
    assert token.expiration == NOW + timedelta(seconds=28800)
    assert _cached(path) == expected_writeback
    assert stat.S_IMODE(path.stat().st_mode) == 0o600


# ---------------------------------------------------------------------------
# Refresh failures and debouncing
# ---------------------------------------------------------------------------


@pytest.fixture
def token_in_refresh_window(write_cached_token: Callable[..., Path]) -> Path:
    """Cache a refreshable token that expires in three minutes."""
    expires_at = (NOW + timedelta(minutes=3)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return write_cached_token({**FULL_TOKEN, "expiresAt": expires_at})


@pytest.mark.usefixtures("frozen_now", "token_in_refresh_window")
@pytest.mark.parametrize(
    "error",
    [InvalidGrantException(message="revoked"), ConnectionError("network down")],
    ids=["service-error", "connection-error"],
)
async def test_failed_refresh_falls_back_to_cached_token(
    mode: Mode, error: Exception
) -> None:
    oidc = _FakeOIDC(error)
    provider = _provider(mode, oidc)

    token = await _get_token(provider)

    assert token.token == "cachedtoken"
    assert len(oidc.requests) == 1


@pytest.mark.usefixtures("frozen_now", "token_in_refresh_window")
async def test_failed_refresh_is_logged(
    mode: Mode, caplog: pytest.LogCaptureFixture
) -> None:
    provider = _provider(mode, _FakeOIDC(InvalidGrantException(message="revoked")))

    with caplog.at_level(logging.DEBUG, logger="aws_credentials_sso"):
        await _get_token(provider)

    assert len(caplog.records) == 1
    assert caplog.records[0].levelno == logging.DEBUG
    message = caplog.records[0].getMessage()
    assert "sso-session 'admin' failed" in message
    # The error's repr names its type, since a service error's str can be empty.
    assert "InvalidGrantException" in message
    assert "revoked" in message


@pytest.mark.usefixtures("frozen_now")
async def test_failed_refresh_of_expired_token_raises(
    mode: Mode, write_cached_token: Callable[..., Path]
) -> None:
    write_cached_token(REFRESHABLE_EXPIRED_TOKEN)
    error = InvalidGrantException(message="revoked")
    provider = _provider(mode, _FakeOIDC(error))

    with pytest.raises(ExpiredSsoTokenError) as exc_info:
        await _get_token(provider)

    # The refresh failure is kept as the cause, so the user can see why.
    assert exc_info.value.__cause__ is error


@pytest.mark.usefixtures("frozen_now")
@pytest.mark.parametrize(
    "cached_token",
    [
        pytest.param(
            {"accessToken": "cachedtoken", "expiresAt": "2021-12-25T13:33:00Z"},
            id="no-refresh-token",
        ),
        pytest.param(
            {
                **FULL_TOKEN,
                "expiresAt": "2021-12-25T13:33:00Z",
                "registrationExpiresAt": "2021-11-25T13:30:00Z",
            },
            id="expired-registration",
        ),
    ],
)
async def test_unrefreshable_token_in_refresh_window_is_used_without_refresh(
    mode: Mode,
    write_cached_token: Callable[..., Path],
    cached_token: dict[str, str],
) -> None:
    write_cached_token(cached_token)
    oidc = _FakeOIDC()
    provider = _provider(mode, oidc)

    token = await _get_token(provider)

    assert token.token == "cachedtoken"
    assert oidc.requests == []


@pytest.mark.usefixtures("frozen_now")
async def test_token_without_registration_expiry_is_refreshed(
    mode: Mode, write_cached_token: Callable[..., Path]
) -> None:
    # registrationExpiresAt is optional: the three secrets are enough.
    cached = {
        key: value
        for key, value in REFRESHABLE_EXPIRED_TOKEN.items()
        if key != "registrationExpiresAt"
    }
    path = write_cached_token(cached)
    oidc = _FakeOIDC(REFRESH_RESPONSE)
    provider = _provider(mode, oidc)

    token = await _get_token(provider)

    assert token.token == "newtoken"
    assert len(oidc.requests) == 1
    assert "registrationExpiresAt" not in _cached(path)


@pytest.mark.usefixtures("token_in_refresh_window")
async def test_refresh_is_attempted_at_most_every_thirty_seconds(
    mode: Mode, frozen_now: Callable[[datetime], None]
) -> None:
    oidc = _FakeOIDC(ConnectionError("down"), ConnectionError("down"))
    provider = _provider(mode, oidc)

    await _get_token(provider)
    frozen_now(NOW + timedelta(seconds=29))
    await _get_token(provider)
    assert len(oidc.requests) == 1

    frozen_now(NOW + timedelta(seconds=30))
    await _get_token(provider)
    assert len(oidc.requests) == 2


async def test_debounced_refresh_never_returns_expired_token(
    mode: Mode,
    frozen_now: Callable[[datetime], None],
    write_cached_token: Callable[..., Path],
) -> None:
    expires_at = (NOW + timedelta(seconds=10)).strftime("%Y-%m-%dT%H:%M:%SZ")
    write_cached_token({**FULL_TOKEN, "expiresAt": expires_at})
    oidc = _FakeOIDC(ConnectionError("down"))
    provider = _provider(mode, oidc)

    assert (await _get_token(provider)).token == "cachedtoken"

    # The token expired since the failed attempt, and it's too soon to try again.
    frozen_now(NOW + timedelta(seconds=20))
    with pytest.raises(ExpiredSsoTokenError):
        await _get_token(provider)
    assert len(oidc.requests) == 1


@pytest.mark.usefixtures("frozen_now")
@pytest.mark.parametrize(
    "response",
    [
        pytest.param(CreateTokenOutput(expires_in=28800), id="no-access-token"),
        pytest.param(CreateTokenOutput(access_token="newtoken"), id="no-expires-in"),
    ],
)
async def test_incomplete_refresh_response_falls_back(
    mode: Mode, token_in_refresh_window: Path, response: CreateTokenOutput
) -> None:
    oidc = _FakeOIDC(response)
    provider = _provider(mode, oidc)

    token = await _get_token(provider)

    assert token.token == "cachedtoken"
    assert _cached(token_in_refresh_window)["accessToken"] == "cachedtoken"


async def test_refreshed_token_expiration_counts_from_the_request(
    mode: Mode,
    frozen_now: Callable[[datetime], None],
    write_cached_token: Callable[..., Path],
) -> None:
    write_cached_token(REFRESHABLE_EXPIRED_TOKEN)

    def slow_create_token(request: CreateTokenInput) -> CreateTokenOutput:
        frozen_now(NOW + timedelta(seconds=5))  # The call took five seconds.
        return REFRESH_RESPONSE

    provider = _provider(mode, slow_create_token)

    token = await _get_token(provider)

    assert token.expiration == NOW + timedelta(seconds=28800)


@pytest.mark.usefixtures("frozen_now")
async def test_refreshed_token_is_used_when_cache_write_fails(
    mode: Mode, token_in_refresh_window: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def failing_write(session_name: str, token: SsoToken) -> None:
        raise PermissionError("read-only cache")

    module = (
        "aws_credentials_sso.tokens"
        if mode == "sync"
        else "aws_credentials_sso.aio.tokens"
    )
    monkeypatch.setattr(f"{module}.write_token", failing_write)
    provider = _provider(mode, _FakeOIDC(REFRESH_RESPONSE))

    token = await _get_token(provider)

    assert token.token == "newtoken"
    assert _cached(token_in_refresh_window)["accessToken"] == "cachedtoken"


@pytest.mark.usefixtures("frozen_now")
async def test_unsaved_refreshed_token_is_reused(
    mode: Mode, write_cached_token: Callable[..., Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    write_cached_token(REFRESHABLE_EXPIRED_TOKEN)

    def failing_write(session_name: str, token: SsoToken) -> None:
        raise PermissionError("read-only cache")

    module = (
        "aws_credentials_sso.tokens"
        if mode == "sync"
        else "aws_credentials_sso.aio.tokens"
    )
    monkeypatch.setattr(f"{module}.write_token", failing_write)
    oidc = _FakeOIDC(REFRESH_RESPONSE)
    provider = _provider(mode, oidc)

    first = await _get_token(provider)
    # The token kept on the resolver is a copy, so a caller changing the returned
    # identity doesn't change what the next call returns.
    first.token = "changed"
    # The cache still holds the expired token, and a refresh isn't allowed yet.
    second = await _get_token(provider)

    assert second.token == "newtoken"
    assert len(oidc.requests) == 1


@pytest.mark.usefixtures("frozen_now")
async def test_missing_cache_directory_fails_the_next_call(
    mode: Mode, token_in_refresh_window: Path
) -> None:
    # The resolver doesn't create the cache directory. If it's removed after the
    # token is read, the write fails and that call still returns the refreshed
    # token, but the next call can't read the cache and fails.
    import aws_credentials_sso._token as token_module

    real_load = token_module.load_token

    def load_then_remove_directory(session_name: str) -> SsoToken:
        token = real_load(session_name)
        token_in_refresh_window.unlink()
        token_in_refresh_window.parent.rmdir()
        return token

    module = (
        "aws_credentials_sso.tokens"
        if mode == "sync"
        else "aws_credentials_sso.aio.tokens"
    )
    oidc = _FakeOIDC(REFRESH_RESPONSE)
    provider = _provider(mode, oidc)

    with patch(f"{module}.load_token", side_effect=load_then_remove_directory):
        first = await _get_token(provider)

    assert first.token == "newtoken"
    assert not token_in_refresh_window.parent.exists()
    with pytest.raises(SsoTokenError):
        await _get_token(provider)
    assert len(oidc.requests) == 1


@pytest.mark.usefixtures("frozen_now")
async def test_token_is_reread_from_cache_on_every_call(
    mode: Mode, write_cached_token: Callable[..., Path]
) -> None:
    path = write_cached_token(FULL_TOKEN)
    provider = _provider(mode, _FakeOIDC())

    assert (await _get_token(provider)).token == "cachedtoken"
    # Another process, such as `aws sso login`, replaced the cached token.
    path.write_text(json.dumps({**FULL_TOKEN, "accessToken": "relogintoken"}))
    assert (await _get_token(provider)).token == "relogintoken"


# ---------------------------------------------------------------------------
# Client lifecycle and concurrency
# ---------------------------------------------------------------------------


@pytest.mark.usefixtures("frozen_now")
async def test_closes_oidc_client_it_creates(
    mode: Mode, write_cached_token: Callable[..., Path]
) -> None:
    write_cached_token(REFRESHABLE_EXPIRED_TOKEN)
    oidc = _FakeOIDC(REFRESH_RESPONSE)
    provider = _provider(mode)

    with _patched_client_class(mode, oidc) as client_class:
        await _get_token(provider)

    exit_method = "__exit__" if mode == "sync" else "__aexit__"
    getattr(client_class.return_value, exit_method).assert_called_once()
    config = client_class.call_args.kwargs["config"]
    assert config.region == SSO_REGION

    # The fake client didn't close the real transport the config created.
    if mode == "sync":
        config.transport.close()
    else:
        assert isinstance(config.transport, AIOHTTPClient)
        await config.transport.close()


@pytest.mark.usefixtures("token_in_refresh_window")
async def test_reuses_oidc_client_for_callers_http_client(
    mode: Mode, frozen_now: Callable[[datetime], None]
) -> None:
    http_client = Mock()
    oidc = _FakeOIDC(ConnectionError("down"), ConnectionError("down"))
    provider = _provider(mode, http_client=http_client)

    with _patched_client_class(mode, oidc) as client_class:
        await _get_token(provider)
        frozen_now(NOW + timedelta(seconds=30))
        await _get_token(provider)

    # The client is created once and never closed, since that would close the
    # caller's HTTP client.
    assert len(oidc.requests) == 2
    client_class.assert_called_once()
    exit_method = "__exit__" if mode == "sync" else "__aexit__"
    getattr(client_class.return_value, exit_method).assert_not_called()
    assert client_class.call_args.kwargs["config"].transport is http_client


@pytest.mark.usefixtures("frozen_now")
def test_concurrent_threads_share_one_refresh(
    write_cached_token: Callable[..., Path],
) -> None:
    write_cached_token(REFRESHABLE_EXPIRED_TOKEN)
    oidc = _FakeOIDC(REFRESH_RESPONSE)

    def slow_oidc(request: CreateTokenInput) -> CreateTokenOutput:
        time.sleep(0.05)  # Keep the refresh in flight while other threads arrive.
        return oidc(request)

    provider = _provider("sync", slow_oidc)
    assert isinstance(provider, SsoTokenResolver)
    with ThreadPoolExecutor(max_workers=10) as pool:
        futures = [pool.submit(provider.get_identity, properties={}) for _ in range(10)]
    tokens = [future.result() for future in futures]

    assert len(oidc.requests) == 1
    assert all(token.token == "newtoken" for token in tokens)


@pytest.mark.usefixtures("frozen_now")
async def test_concurrent_tasks_share_one_refresh(
    write_cached_token: Callable[..., Path],
) -> None:
    write_cached_token(REFRESHABLE_EXPIRED_TOKEN)
    oidc = _FakeOIDC(REFRESH_RESPONSE)

    async def slow_oidc(request: CreateTokenInput) -> CreateTokenOutput:
        await asyncio.sleep(0.05)  # Keep the refresh in flight while others arrive.
        return oidc(request)

    provider = _provider("async", slow_oidc)

    tokens = await asyncio.gather(*(_get_token(provider) for _ in range(10)))

    assert len(oidc.requests) == 1
    assert all(token.token == "newtoken" for token in tokens)


async def test_cache_read_does_not_block_event_loop(
    write_cached_token: Callable[..., Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    from aws_credentials_sso._token import load_token

    write_cached_token({**FULL_TOKEN, "expiresAt": "2099-01-01T00:00:00Z"})

    def slow_load_token(session_name: str) -> SsoToken:
        time.sleep(0.3)  # A slow disk.
        return load_token(session_name)

    monkeypatch.setattr("aws_credentials_sso.aio.tokens.load_token", slow_load_token)
    provider = _provider("async", _FakeOIDC())
    ticks = 0

    async def tick() -> None:
        nonlocal ticks
        while True:
            await asyncio.sleep(0.01)
            ticks += 1

    ticker = asyncio.create_task(tick())
    await _get_token(provider)
    ticker.cancel()

    # If the read blocked the loop, the ticker couldn't run while it waited.
    assert ticks >= 10


def test_write_token_writes_owner_only_file(tmp_path: Path) -> None:
    from aws_credentials_sso._token import write_token

    token = SsoToken(token="t", expiration=datetime(2099, 1, 1, tzinfo=UTC))
    path = token_cache_path(SESSION_NAME)
    path.parent.mkdir(parents=True)

    write_token(SESSION_NAME, token)

    assert _cached(path) == {"accessToken": "t", "expiresAt": "2099-01-01T00:00:00Z"}
    assert [p.name for p in path.parent.iterdir()] == [path.name]
    assert stat.S_IMODE(path.stat().st_mode) == 0o600


def test_write_token_does_not_create_cache_directory(tmp_path: Path) -> None:
    from aws_credentials_sso._token import write_token

    token = SsoToken(token="t", expiration=datetime(2099, 1, 1, tzinfo=UTC))

    with pytest.raises(FileNotFoundError):
        write_token(SESSION_NAME, token)

    assert not (tmp_path / ".aws").exists()


def test_concurrent_writers_never_share_a_temporary_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Two providers for one session may refresh at once; neither may truncate
    the other's half-written file, or the cache ends up as invalid JSON."""
    import aws_credentials_sso._token as token_module

    first = SsoToken(token="first" * 50, expiration=datetime(2099, 1, 1, tzinfo=UTC))
    second = SsoToken(token="second", expiration=datetime(2099, 1, 1, tzinfo=UTC))
    token_cache_path(SESSION_NAME).parent.mkdir(parents=True)
    real_fdopen = os.fdopen
    second_written = False

    def fdopen_then_interleave(fd: int, *args: Any, **kwargs: Any) -> Any:
        # While the first writer holds its open temp file, a second writer runs
        # to completion. With a shared temp name it would truncate the first
        # writer's file and the first writer's os.replace would then publish
        # the second token's bytes followed by the first's tail.
        nonlocal second_written
        if not second_written:
            second_written = True
            monkeypatch.setattr(os, "fdopen", real_fdopen)
            token_module.write_token(SESSION_NAME, second)
        return real_fdopen(fd, *args, **kwargs)

    monkeypatch.setattr(os, "fdopen", fdopen_then_interleave)

    token_module.write_token(SESSION_NAME, first)

    path = token_cache_path(SESSION_NAME)
    assert _cached(path)["accessToken"] == "first" * 50  # Last writer wins, intact.
    assert [p.name for p in path.parent.iterdir()] == [path.name]


async def test_missing_home_directory_raises_token_error(
    mode: Mode, monkeypatch: pytest.MonkeyPatch
) -> None:
    def no_home(self: Path) -> Path:
        raise RuntimeError("Could not determine home directory.")

    monkeypatch.setattr(Path, "expanduser", no_home)
    provider = _provider(mode, _FakeOIDC())

    with pytest.raises(SsoTokenError, match="could not be located"):
        await _get_token(provider)
