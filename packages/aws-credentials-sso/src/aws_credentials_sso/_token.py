# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""SSO token cache logic shared by the sync and async token resolvers."""

from __future__ import annotations

import hashlib
import json
import logging
import os
import tempfile
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

from smithy_aws_core.identity import AWSCredentialsIdentity, AWSIdentityProperties
from smithy_core.exceptions import SmithyIdentityError
from smithy_core.interfaces.identity import IdentityResolver
from smithy_core.program import Program
from smithy_http.identity import TokenIdentity

if TYPE_CHECKING:
    from aws_sdk_sso_oidc.models import CreateTokenInput, CreateTokenOutput

logger = logging.getLogger(__name__)

REFRESH_WINDOW = timedelta(minutes=5)
"""How long before a token expires its resolver starts trying to refresh it."""

REFRESH_INTERVAL = timedelta(seconds=30)
"""The least time between two refresh attempts by one token resolver."""

_CACHE_DIR = Path("~", ".aws", "sso", "cache")
_REFRESH_GRANT_TYPE = "refresh_token"  # noqa: S105
_TIMESTAMP_FORMAT = "%Y-%m-%dT%H:%M:%SZ"

UNUSED_CREDENTIALS_MESSAGE = (
    "GetRoleCredentials and CreateToken are sent unsigned, so their clients have no "
    "credentials."
)


class SsoTokenError(SmithyIdentityError):
    """Raised when the cached SSO token is missing, invalid, or can't be used."""


class ExpiredSsoTokenError(SsoTokenError):
    """Raised when the cached SSO token has expired and couldn't be refreshed."""


class UnusedCredentialsResolver(
    IdentityResolver[AWSCredentialsIdentity, AWSIdentityProperties]
):
    """The credentials resolver for the SSO and SSO OIDC clients.

    Their calls are never signed, so this is never asked for credentials. Setting it
    keeps the clients from building their own default credential chain, which would
    include the SSO provider again.
    """

    def get_identity(
        self, *, properties: AWSIdentityProperties
    ) -> AWSCredentialsIdentity:
        raise SmithyIdentityError(UNUSED_CREDENTIALS_MESSAGE)


@dataclass(kw_only=True)
class SsoToken(TokenIdentity):
    """An IAM Identity Center access token from the SSO token cache.

    It is the token resolver's internal record of the cache entry, carrying the
    extra fields the resolver needs to refresh the token. The AWS CLI writes
    the cache when ``aws sso login`` runs. The access token, the refresh token and
    the client secret are left out of the ``repr`` so they don't end up in logs.
    """

    token: str = field(repr=False)
    """The access token, treated as an opaque string."""

    refresh_token: str | None = field(default=None, repr=False)
    """The refresh token, if the login flow issued one."""

    client_id: str | None = None
    """The OIDC client registration ID used to refresh the token."""

    client_secret: str | None = field(default=None, repr=False)
    """The OIDC client registration secret used to refresh the token."""

    registration_expires_at: datetime | None = None
    """When the OIDC client registration expires."""

    region: str | None = None
    """The ``sso_region`` the token was created for, kept for other tools."""

    start_url: str | None = None
    """The ``sso_start_url`` the token was created for, kept for other tools."""

    def __post_init__(self) -> None:
        # ``TokenIdentity`` lets ``expiration`` be None for tokens that never
        # expire. A cached SSO token always has one; the cache and CreateToken
        # both require it, and the refresh logic counts on it.
        if self.expiration is None:
            raise ValueError("An SSO token must have an expiration.")
        super().__post_init__()

    @property
    def is_expired(self) -> bool:
        """Whether the access token has expired."""
        return _utcnow() >= self._expires_at

    @property
    def needs_refresh(self) -> bool:
        """Whether the access token is within its refresh window."""
        return _utcnow() >= self._expires_at - REFRESH_WINDOW

    @property
    def can_refresh(self) -> bool:
        """Whether the cache holds a usable refresh token and client registration."""
        if (
            self.refresh_token is None
            or self.client_id is None
            or self.client_secret is None
        ):
            return False
        return (
            self.registration_expires_at is None
            or _utcnow() < self.registration_expires_at
        )

    @property
    def _expires_at(self) -> datetime:
        assert self.expiration is not None  # noqa: S101  Checked in __post_init__.
        return self.expiration


@dataclass
class RefreshState:
    """When a token resolver last tried to refresh its session's token."""

    last_attempt: datetime | None = None

    unsaved: SsoToken | None = None
    """A refreshed token that couldn't be written to the cache."""

    def may_attempt(self) -> bool:
        return (
            self.last_attempt is None
            or _utcnow() - self.last_attempt >= REFRESH_INTERVAL
        )


def token_cache_path(session_name: str) -> Path:
    """Return where the token for an ``sso-session`` is cached.

    The file is named by the SHA-1 hash of the session name, under
    ``~/.aws/sso/cache/``.
    """
    digest = hashlib.sha1(session_name.encode("utf-8"), usedforsecurity=False)
    return _CACHE_DIR.expanduser() / f"{digest.hexdigest()}.json"


def load_token(session_name: str) -> SsoToken:
    """Read the cached token for an ``sso-session``.

    :raises SsoTokenError: If the cache file is missing or not a valid token.
    """
    try:
        path = token_cache_path(session_name)
    except RuntimeError as e:  # expanduser() found no home directory.
        raise SsoTokenError(
            f"The SSO token cache for sso-session '{session_name}' could not be "
            f"located: {e}"
        ) from e
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SsoTokenError(
            f"No cached SSO token was found for sso-session '{session_name}'. Run "
            f"'aws sso login --sso-session {session_name}' to create one."
        ) from None
    except (OSError, UnicodeDecodeError, ValueError) as e:
        raise SsoTokenError(
            f"The cached SSO token for sso-session '{session_name}' at '{path}' "
            f"could not be read: {e}"
        ) from e
    try:
        return _token_from_cache(data)
    except ValueError as e:
        raise SsoTokenError(
            f"The cached SSO token for sso-session '{session_name}' at '{path}' is "
            f"invalid: {e}. Run 'aws sso login --sso-session {session_name}' to "
            "create a new one."
        ) from e


def write_token(session_name: str, token: SsoToken) -> None:
    """Write a refreshed token to the cache, readable only by the current user.

    The token is written to a new temporary file that is then moved over the cache
    file, so another reader never sees a partial token and two writers (two
    resolvers for the same session, in one process or in several) never share a
    temporary file. The cache directory must already exist, as it does after
    ``aws sso login``; a missing directory fails the write like any other
    ``OSError``.
    """
    path = token_cache_path(session_name)
    content = json.dumps(_token_to_cache(token), indent=2).encode("utf-8")
    # mkstemp creates the file exclusively with mode 0o600 and a unique name.
    fd, temporary = tempfile.mkstemp(
        dir=path.parent, prefix=f".{path.name}.", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(content)
        os.replace(temporary, path)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise


def resolve_token(
    *,
    session_name: str,
    load: Callable[[str], Any],
    create_token: Callable[[CreateTokenInput], Any],
    write: Callable[[str, SsoToken], Any],
    state: RefreshState,
) -> Program[SsoToken]:
    """Load the cached token, refreshing it when it's about to expire.

    The token is read from the cache on every call, so a login or a refresh by
    another process is picked up. When the token is within its refresh window and
    the cache holds a refresh token, ``CreateToken`` is called at most once every
    ``REFRESH_INTERVAL``, and a new token is written back to the cache. If the
    write fails, the new token is kept in ``state`` and used while it's newer than
    the cached one. If the refresh fails for any reason, the cached token is used
    until it expires.

    The sync and async resolvers run this with ``run_program`` and
    ``run_program_async``, passing in their own load, call, and write.

    :raises ExpiredSsoTokenError: If the cached token has expired and couldn't be
        refreshed.
    """
    token: SsoToken = yield lambda: load(session_name)
    unsaved = state.unsaved
    if unsaved is not None and _expiration(unsaved) > _expiration(token):
        token = unsaved
    if not token.needs_refresh:
        return token

    refresh_error: Exception | None = None
    if token.can_refresh and state.may_attempt():
        # Taken before the call so the token's expiration isn't later than the
        # service's by the request's latency.
        issued_at = _utcnow()
        state.last_attempt = issued_at
        request = create_token_input(token)
        try:
            response = yield lambda: create_token(request)
            refreshed = token_from_response(token, response, issued_at=issued_at)
        except Exception as e:  # noqa: BLE001  The cached token is used instead.
            refresh_error = e
            refreshed = None
            logger.debug(
                "Refreshing the SSO token for sso-session '%s' failed; the cached "
                "token is used until it expires: %r",
                session_name,
                e,
            )
        if refreshed is not None:
            try:
                yield lambda: write(session_name, refreshed)
                state.unsaved = None
            except OSError as e:
                # The refreshed token is still good for this process.
                state.unsaved = refreshed
                logger.debug(
                    "The refreshed SSO token for sso-session '%s' could not be "
                    "written to the cache: %r",
                    session_name,
                    e,
                )
            return refreshed

    if token.is_expired:
        raise ExpiredSsoTokenError(
            f"The cached SSO token for sso-session '{session_name}' has expired and "
            f"could not be refreshed. Run 'aws sso login --sso-session "
            f"{session_name}' to create a new one."
        ) from refresh_error
    return token


def create_token_input(token: SsoToken) -> CreateTokenInput:
    from aws_sdk_sso_oidc.models import CreateTokenInput

    return CreateTokenInput(
        client_id=token.client_id,
        client_secret=token.client_secret,
        grant_type=_REFRESH_GRANT_TYPE,
        refresh_token=token.refresh_token,
    )


def token_from_response(
    previous: SsoToken, response: CreateTokenOutput, *, issued_at: datetime
) -> SsoToken:
    """Build the refreshed token, keeping the registration from the previous one.

    :param issued_at: When the ``CreateToken`` request was sent; the response's
        ``expiresIn`` counts from there.
    :raises SmithyIdentityError: If the response has no access token or no
        expiration.
    """
    if response.access_token is None:
        raise SmithyIdentityError(
            "SSO OIDC CreateToken response did not contain an access token."
        )
    # ``expiresIn`` defaults to 0 in the model, so a missing member reads as 0.
    if response.expires_in is None or response.expires_in <= 0:
        raise SmithyIdentityError(
            "SSO OIDC CreateToken response did not contain a valid expiration."
        )
    return SsoToken(
        token=response.access_token,
        expiration=issued_at + timedelta(seconds=response.expires_in),
        refresh_token=response.refresh_token,
        client_id=previous.client_id,
        client_secret=previous.client_secret,
        registration_expires_at=previous.registration_expires_at,
        region=previous.region,
        start_url=previous.start_url,
    )


def _utcnow() -> datetime:
    return datetime.now(UTC)


def _expiration(token: SsoToken) -> datetime:
    assert token.expiration is not None  # noqa: S101  Checked in __post_init__.
    return token.expiration


def _token_from_cache(data: Any) -> SsoToken:
    if not isinstance(data, dict):
        raise ValueError("the token must be a JSON object")
    fields = cast(dict[str, Any], data)
    return SsoToken(
        token=_required_str(fields, "accessToken"),
        expiration=_parse_timestamp(_required_str(fields, "expiresAt")),
        refresh_token=_optional_str(fields, "refreshToken"),
        client_id=_optional_str(fields, "clientId"),
        client_secret=_optional_str(fields, "clientSecret"),
        registration_expires_at=_parse_optional_timestamp(
            _optional_str(fields, "registrationExpiresAt")
        ),
        region=_optional_str(fields, "region"),
        start_url=_optional_str(fields, "startUrl"),
    )


def _token_to_cache(token: SsoToken) -> dict[str, str]:
    assert token.expiration is not None  # noqa: S101  Checked in __post_init__.
    data = {
        "accessToken": token.token,
        "expiresAt": _format_timestamp(token.expiration),
        "refreshToken": token.refresh_token,
        "clientId": token.client_id,
        "clientSecret": token.client_secret,
        "registrationExpiresAt": (
            None
            if token.registration_expires_at is None
            else _format_timestamp(token.registration_expires_at)
        ),
        "region": token.region,
        "startUrl": token.start_url,
    }
    return {key: value for key, value in data.items() if value is not None}


def _required_str(data: dict[str, Any], key: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value:
        raise ValueError(f"'{key}' is missing or not a string")
    return value


def _optional_str(data: dict[str, Any], key: str) -> str | None:
    value = data.get(key)
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError(f"'{key}' is not a string")
    return value


def _parse_timestamp(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed


def _parse_optional_timestamp(value: str | None) -> datetime | None:
    return None if value is None else _parse_timestamp(value)


def _format_timestamp(value: datetime) -> str:
    return value.astimezone(UTC).strftime(_TIMESTAMP_FORMAT)
