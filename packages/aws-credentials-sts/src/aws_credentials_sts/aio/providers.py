# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
from smithy_aws_core.aio.identity.chain.provider import AsyncChainSetup
from smithy_aws_core.business_metrics import AwsFeatureId
from smithy_aws_core.identity import AWSCredentialsIdentity
from smithy_aws_core.identity.chain import Standard, StandardProvider
from smithy_core.interfaces.identity import Identity

from .._assume_role import is_assume_role_profile
from .._web_identity import (
    ENV_FEATURE_IDS,
    PROFILE_FEATURE_IDS,
    WebIdentityConfig,
    env_config,
    profile_config,
)
from .resolvers import (
    AsyncProfileAssumeRoleCredentialsResolver,
    AsyncWebIdentityCredentialsResolver,
)


class AsyncProfileAssumeRoleProvider:
    """Adds an STS AssumeRole resolver to the async credential chain."""

    feature_ids: tuple[AwsFeatureId, ...] = ()
    """The features the chain records for this provider's resolver.

    The chain reads this when a resolver is added, so ``setup`` sets it from the
    resolver's role chain, which includes the source providers' features. The value
    is only meaningful between that assignment and the ``add_terminal_resolver``
    call that follows it; the chain creates a provider per ``IdentityChain.create``,
    so no other chain sees it.
    """

    @property
    def name(self) -> str:
        """Return the canonical provider name."""
        return StandardProvider.PROFILE_ASSUME_ROLE.canonical_name

    @property
    def ordering(self) -> Standard:
        """Return the provider's standard chain position."""
        return Standard(slot=StandardProvider.PROFILE_ASSUME_ROLE)

    async def setup(
        self, identity_type: type[Identity], setup: AsyncChainSetup
    ) -> None:
        """Add a terminal resolver when the active profile assumes a role."""
        if identity_type is not AWSCredentialsIdentity:
            return
        profile_name = setup.profile_name
        config_file = setup.config_file
        if profile_name is None or config_file is None:
            return
        if is_assume_role_profile(config_file, profile_name):
            resolver = AsyncProfileAssumeRoleCredentialsResolver(
                profile_name=profile_name,
                config_file=config_file,
                region_override=setup.region_override,
                http_client=setup.http_client,
            )
            self.feature_ids = await resolver._role_chain_feature_ids()  # pyright: ignore[reportPrivateUsage]
            setup.add_terminal_resolver(resolver)


class AsyncWebIdentityTokenEnvProvider:
    """Adds a web identity resolver configured by environment variables."""

    feature_ids: tuple[AwsFeatureId, ...] = ENV_FEATURE_IDS
    """The features recorded when this provider's resolver returns credentials."""

    @property
    def name(self) -> str:
        """Return the canonical provider name."""
        return StandardProvider.WEB_IDENTITY_TOKEN_ENV.canonical_name

    @property
    def ordering(self) -> Standard:
        """Return the provider's standard chain position."""
        return Standard(slot=StandardProvider.WEB_IDENTITY_TOKEN_ENV)

    async def setup(
        self, identity_type: type[Identity], setup: AsyncChainSetup
    ) -> None:
        """Add a terminal resolver when the web identity variables are set."""
        if identity_type is not AWSCredentialsIdentity:
            return
        if (
            config := env_config(
                profile_name=setup.profile_name, region_override=setup.region_override
            )
        ) is not None:
            setup.add_terminal_resolver(_web_identity_resolver(config, setup))


class AsyncProfileWebIdentityProvider:
    """Adds a web identity resolver configured by the active profile."""

    feature_ids: tuple[AwsFeatureId, ...] = PROFILE_FEATURE_IDS
    """The features recorded when this provider's resolver returns credentials."""

    @property
    def name(self) -> str:
        """Return the canonical provider name."""
        return StandardProvider.PROFILE_WEB_IDENTITY.canonical_name

    @property
    def ordering(self) -> Standard:
        """Return the provider's standard chain position."""
        return Standard(slot=StandardProvider.PROFILE_WEB_IDENTITY)

    async def setup(
        self, identity_type: type[Identity], setup: AsyncChainSetup
    ) -> None:
        """Add a terminal resolver when the active profile sets a token file."""
        if identity_type is not AWSCredentialsIdentity:
            return
        if (
            config := profile_config(
                config_file=setup.config_file,
                profile_name=setup.profile_name,
                region_override=setup.region_override,
            )
        ) is not None:
            setup.add_terminal_resolver(_web_identity_resolver(config, setup))


def _web_identity_resolver(
    config: WebIdentityConfig, setup: AsyncChainSetup
) -> AsyncWebIdentityCredentialsResolver:
    return AsyncWebIdentityCredentialsResolver(
        role_arn=config.role_arn,
        web_identity_token_file=config.web_identity_token_file,
        role_session_name=config.role_session_name,
        region=config.region,
        http_client=setup.http_client,
    )
