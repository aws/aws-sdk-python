# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
from smithy_aws_core.aio.identity.chain.provider import AsyncChainSetup
from smithy_aws_core.business_metrics import AwsFeatureId
from smithy_aws_core.identity import AWSCredentialsIdentity
from smithy_aws_core.identity.chain import Standard, StandardProvider
from smithy_core.aio.interfaces.identity import AsyncIdentityResolver
from smithy_core.interfaces.identity import Identity
from smithy_http.identity import TokenIdentity, TokenIdentityProperties

from .._config import (
    CREDENTIALS_FEATURE_IDS,
    SsoConfigurationError,
    SsoProfileConfig,
    SsoSessionConfig,
    profile_config,
    token_config,
)
from .resolvers import AsyncSsoCredentialsResolver
from .tokens import AsyncSsoTokenResolver


class AsyncProfileSsoSessionProvider:
    """Adds the SSO resolver the active profile's ``sso-session`` configures.

    In a credentials chain the profile must also set ``sso_account_id`` and
    ``sso_role_name``; the resolver then calls ``GetRoleCredentials``. In a token
    chain the ``sso_session`` alone is enough; the resolver is the session's token
    provider.
    """

    feature_ids: tuple[AwsFeatureId, ...] = ()
    """The features the chain records for this provider's resolver.

    The chain reads this when a resolver is added, so ``setup`` sets it for the
    identity type it is adding a resolver for. The value is only meaningful between
    that assignment and the ``add_terminal_resolver`` call that follows it; the
    chain creates a provider per ``AsyncIdentityChain.create``, so no other chain
    sees it.
    """

    @property
    def name(self) -> str:
        """Return the canonical provider name."""
        return StandardProvider.PROFILE_SSO_SESSION.canonical_name

    @property
    def ordering(self) -> Standard:
        """Return the provider's standard chain position."""
        return Standard(slot=StandardProvider.PROFILE_SSO_SESSION)

    async def setup(
        self, identity_type: type[Identity], setup: AsyncChainSetup
    ) -> None:
        """Add a terminal resolver when the active profile names an ``sso-session``."""
        if identity_type is AWSCredentialsIdentity:
            self.feature_ids = CREDENTIALS_FEATURE_IDS
            if (
                config := profile_config(
                    config_file=setup.config_file, profile_name=setup.profile_name
                )
            ) is not None:
                setup.add_terminal_resolver(_sso_resolver(config, setup))
        elif identity_type is TokenIdentity:
            self.feature_ids = ()
            try:
                session = token_config(
                    config_file=setup.config_file, profile_name=setup.profile_name
                )
            except SsoConfigurationError as e:
                # Raised only when a token is requested, so a client that builds
                # a token chain but signs with credentials from elsewhere still works.
                setup.add_terminal_resolver(_AsyncInvalidSessionTokenResolver(e))
                return
            if session is not None:
                setup.add_terminal_resolver(_token_resolver(session, setup))


class _AsyncInvalidSessionTokenResolver(
    AsyncIdentityResolver[TokenIdentity, TokenIdentityProperties]
):
    """Raises the configuration error found while setting up the token chain."""

    def __init__(self, error: SsoConfigurationError) -> None:
        # Only the message is kept, so each call raises a new exception rather
        # than re-raising one whose traceback grows with every raise.
        self._message = str(error)

    async def get_identity(
        self, *, properties: TokenIdentityProperties
    ) -> TokenIdentity:
        raise SsoConfigurationError(self._message)


def _token_resolver(
    session: SsoSessionConfig, setup: AsyncChainSetup
) -> AsyncSsoTokenResolver:
    return AsyncSsoTokenResolver(
        sso_session_name=session.session_name,
        sso_region=session.sso_region,
        http_client=setup.http_client,
    )


def _sso_resolver(
    config: SsoProfileConfig, setup: AsyncChainSetup
) -> AsyncSsoCredentialsResolver:
    return AsyncSsoCredentialsResolver(
        account_id=config.account_id,
        role_name=config.role_name,
        sso_region=config.session.sso_region,
        token_provider=_token_resolver(config.session, setup),
        http_client=setup.http_client,
    )
