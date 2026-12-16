# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
from smithy_aws_core.aio.identity.chain.provider import AsyncChainSetup
from smithy_aws_core.business_metrics import AwsFeatureId
from smithy_aws_core.identity import AWSCredentialsIdentity
from smithy_aws_core.identity.chain import Standard, StandardProvider
from smithy_core.interfaces.identity import Identity

from .._container import is_configured
from .resolvers import AsyncContainerCredentialsResolver


class AsyncEcsContainerProvider:
    """Adds a container credential resolver to the async credential chain."""

    feature_ids: tuple[AwsFeatureId, ...] = (AwsFeatureId.CREDENTIALS_HTTP,)
    """The features recorded when this provider's resolver returns credentials."""

    @property
    def name(self) -> str:
        """Return the canonical provider name."""
        return StandardProvider.ECS_CONTAINER.canonical_name

    @property
    def ordering(self) -> Standard:
        """Return the provider's standard chain position."""
        return Standard(slot=StandardProvider.ECS_CONTAINER)

    async def setup(
        self, identity_type: type[Identity], setup: AsyncChainSetup
    ) -> None:
        """Add a terminal resolver when a container endpoint is configured."""
        if identity_type is AWSCredentialsIdentity and is_configured():
            setup.add_terminal_resolver(
                AsyncContainerCredentialsResolver(http_client=setup.http_client)
            )
