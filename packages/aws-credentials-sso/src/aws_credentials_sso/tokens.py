# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import threading
from typing import TYPE_CHECKING

from smithy_aws_core.config import AwsConfigOverrides
from smithy_core.auth import NoAuthResolver
from smithy_core.interfaces.identity import IdentityResolver
from smithy_core.program import run_program
from smithy_http.identity import TokenIdentity, TokenIdentityProperties
from smithy_http.interfaces import HTTPClient

from ._token import (
    ExpiredSsoTokenError,
    RefreshState,
    SsoTokenError,
    UnusedCredentialsResolver,
    load_token,
    resolve_token,
    write_token,
)

if TYPE_CHECKING:
    from aws_sdk_sso_oidc.client import SSOOIDCClient
    from aws_sdk_sso_oidc.models import CreateTokenInput, CreateTokenOutput

__all__ = (
    "ExpiredSsoTokenError",
    "SsoTokenError",
    "SsoTokenResolver",
)


class SsoTokenResolver(IdentityResolver[TokenIdentity, TokenIdentityProperties]):
    """Resolves the access token of an ``sso-session`` from the SSO token cache.

    This is the SSO member of the default token identity chain, so a client whose
    service uses bearer auth gets its token from the active profile's
    ``sso-session``. The SSO credentials resolver also uses it to authenticate
    ``GetRoleCredentials``.

    The token is read from ``~/.aws/sso/cache/`` on every call, so a login or a
    refresh by another process is picked up. When the token is about to expire and
    the cache holds a refresh token, it's refreshed with SSO OIDC ``CreateToken``
    and written back to the cache. The resolver can't log in: when there is no
    usable token, run ``aws sso login`` for the session.

    :param sso_session_name: The name of the ``sso-session`` section in the shared
        config file.
    :param sso_region: The region that hosts the IAM Identity Center instance,
        which the refresh call is sent to.
    :param http_client: The HTTP client to call SSO OIDC with.
    """

    def __init__(
        self,
        *,
        sso_session_name: str,
        sso_region: str,
        http_client: HTTPClient | None = None,
    ) -> None:
        self._sso_session_name = sso_session_name
        self._sso_region = sso_region
        self._http_client = http_client
        self._client: SSOOIDCClient | None = None
        self._refresh_state = RefreshState()
        self._lock = threading.Lock()

    def get_identity(self, *, properties: TokenIdentityProperties) -> TokenIdentity:
        """Return the cached token, refreshing it first if it's about to expire.

        The returned identity holds only the access token and its expiration. The
        token is kept on the resolver only when a refresh couldn't be written to the
        cache. ``invalidate`` is the protocol's no-op, so it doesn't drop that token.

        :raises SsoTokenError: If the cached token is missing or invalid.
        :raises ExpiredSsoTokenError: If the token has expired and couldn't be
            refreshed.
        """
        # One caller refreshes at a time, so concurrent callers share one refresh
        # and never read a token another thread is replacing.
        with self._lock:
            token = run_program(
                resolve_token(
                    session_name=self._sso_session_name,
                    load=load_token,
                    create_token=self._create_token,
                    write=write_token,
                    state=self._refresh_state,
                )
            )
        # A new identity, so the refresh token and client secret stay inside the
        # resolver and a caller can't change the token kept in its state.
        return TokenIdentity(token=token.token, expiration=token.expiration)

    def _create_token(self, request: CreateTokenInput) -> CreateTokenOutput:
        from aws_sdk_sso_oidc.client import SSOOIDCClient
        from aws_sdk_sso_oidc.config import SSOOIDCConfig

        overrides: AwsConfigOverrides = {
            "region": self._sso_region,
            "aws_credentials_identity_resolver": UnusedCredentialsResolver(),
        }
        # The call must be unsigned. The generated auth resolver's unsigned branch
        # compares the APIOperation with the operation's name as a string, which
        # never matches, so without this the call would fall through to SigV4.
        auth_scheme_resolver = NoAuthResolver()
        if self._client is None and self._http_client is not None:
            # CAUTION: never closed, since closing it would close the caller's transport.
            overrides["transport"] = self._http_client
            self._client = SSOOIDCClient(
                config=SSOOIDCConfig.resolve(
                    **overrides, auth_scheme_resolver=auth_scheme_resolver
                )
            )
        if self._client is not None:
            return self._client.create_token(request)
        with SSOOIDCClient(
            config=SSOOIDCConfig.resolve(
                **overrides, auth_scheme_resolver=auth_scheme_resolver
            )
        ) as client:
            return client.create_token(request)
