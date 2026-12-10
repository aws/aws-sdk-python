# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import threading
from typing import TYPE_CHECKING

from smithy_aws_core.config import AwsConfigOverrides
from smithy_aws_core.identity import AWSCredentialsIdentity, AWSIdentityProperties
from smithy_core.auth import NoAuthResolver
from smithy_core.interfaces.identity import IdentityResolver
from smithy_http.identity import TokenIdentity, TokenIdentityProperties
from smithy_http.interfaces import HTTPClient

from ._config import SsoConfigurationError
from ._role_credentials import identity_from_response, role_credentials_input
from ._token import UnusedCredentialsResolver

if TYPE_CHECKING:
    from aws_sdk_sso.client import SSOClient

__all__ = (
    "SsoConfigurationError",
    "SsoCredentialsResolver",
)


class SsoCredentialsResolver(
    IdentityResolver[AWSCredentialsIdentity, AWSIdentityProperties]
):
    """Resolves credentials with an SSO ``GetRoleCredentials`` call.

    The access token is taken from ``token_provider`` each time the credentials are
    refreshed, so a token that was refreshed or renewed by a login is picked up.

    :param account_id: The ID of the account that contains the role.
    :param role_name: The name of the role to get credentials for.
    :param sso_region: The region that hosts the IAM Identity Center instance,
        which the call is sent to.
    :param token_provider: The resolver of the session's access token, normally an
        :class:`~aws_credentials_sso.SsoTokenResolver`.
    :param http_client: The HTTP client to call SSO with.
    """

    def __init__(
        self,
        *,
        account_id: str,
        role_name: str,
        sso_region: str,
        token_provider: IdentityResolver[TokenIdentity, TokenIdentityProperties],
        http_client: HTTPClient | None = None,
    ) -> None:
        self._account_id = account_id
        self._role_name = role_name
        self._sso_region = sso_region
        self._token_provider = token_provider
        self._http_client = http_client
        self._credentials: AWSCredentialsIdentity | None = None
        self._client: SSOClient | None = None
        self._refresh_lock = threading.Lock()

    def get_identity(
        self,
        *,
        properties: AWSIdentityProperties,
    ) -> AWSCredentialsIdentity:
        """Return cached credentials if valid, otherwise call SSO for new ones."""
        # Read the cache once: invalidate() can clear it from another thread.
        credentials = self._credentials
        if credentials is not None and not credentials.is_expired:
            return credentials

        with self._refresh_lock:
            if self._credentials is not None and not self._credentials.is_expired:
                return self._credentials
            self._credentials = self._get_role_credentials()
            return self._credentials

    def invalidate(self) -> None:
        """Discard the cached credentials so the next call fetches new ones."""
        with self._refresh_lock:
            self._credentials = None

    def _get_role_credentials(self) -> AWSCredentialsIdentity:
        from aws_sdk_sso.client import SSOClient
        from aws_sdk_sso.config import SSOConfig

        token = self._token_provider.get_identity(properties={})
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
            self._client = SSOClient(
                config=SSOConfig.resolve(
                    **overrides, auth_scheme_resolver=auth_scheme_resolver
                )
            )
        if self._client is not None:
            return self._call(self._client, token.token)
        with SSOClient(
            config=SSOConfig.resolve(
                **overrides, auth_scheme_resolver=auth_scheme_resolver
            )
        ) as client:
            return self._call(client, token.token)

    def _call(self, client: SSOClient, access_token: str) -> AWSCredentialsIdentity:
        response = client.get_role_credentials(
            role_credentials_input(
                account_id=self._account_id,
                role_name=self._role_name,
                access_token=access_token,
            )
        )
        return identity_from_response(response, account_id=self._account_id)
