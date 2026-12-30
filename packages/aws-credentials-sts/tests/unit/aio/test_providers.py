#  Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
#  SPDX-License-Identifier: Apache-2.0

from collections.abc import Awaitable, Callable, Mapping
from typing import Any

import pytest
from aws_credentials_sts.aio.providers import AsyncProfileAssumeRoleProvider
from aws_credentials_sts.aio.resolvers import AsyncProfileAssumeRoleCredentialsResolver
from smithy_aws_core.aio.identity.chain.provider import AsyncChainSetup
from smithy_aws_core.business_metrics import AwsFeatureId
from smithy_aws_core.config.file_parser import Section, StandardizedOutput
from smithy_aws_core.config.merged_config import MergedConfig
from smithy_aws_core.identity import AWSCredentialsIdentity
from smithy_aws_core.identity.chain import Standard, StandardProvider
from smithy_core.interfaces.identity import Identity

ROLE_ARN = "arn:aws:iam::123456789012:role/MyRole"


class OtherIdentity(Identity):
    """A non-AWS identity type used to verify the provider ignores unknown types."""


@pytest.fixture
def merged_config() -> Callable[..., MergedConfig]:
    def _build(
        profiles: Mapping[str, Mapping[str, str]] | None = None,
    ) -> MergedConfig:
        sections = {
            name: Section(properties=dict(properties))
            for name, properties in (profiles or {}).items()
        }
        return MergedConfig(StandardizedOutput(profiles=sections), StandardizedOutput())

    return _build


@pytest.fixture
def setup_provider() -> Callable[..., Awaitable[AsyncChainSetup]]:
    async def _setup(
        provider: Any,
        *,
        identity_type: type[Identity] = AWSCredentialsIdentity,
        config_file: MergedConfig | None = None,
        profile_name: str,
    ) -> AsyncChainSetup:
        setup = AsyncChainSetup(config_file=config_file, profile_name=profile_name)
        setup.set_current_provider(provider)
        await provider.setup(identity_type, setup)
        return setup

    return _setup


def test_provider_metadata() -> None:
    provider = AsyncProfileAssumeRoleProvider()

    assert provider.name == StandardProvider.PROFILE_ASSUME_ROLE.canonical_name
    assert provider.ordering == Standard(slot=StandardProvider.PROFILE_ASSUME_ROLE)


async def test_ignores_non_aws_identity_type(
    setup_provider: Callable[..., Awaitable[AsyncChainSetup]],
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config({"default": {"role_arn": ROLE_ARN}})
    setup = await setup_provider(
        AsyncProfileAssumeRoleProvider(),
        identity_type=OtherIdentity,
        config_file=config_file,
        profile_name="default",
    )

    assert setup.resolvers == ()
    assert not setup.terminal


async def test_no_profile_name_skips(
    setup_provider: Callable[..., Awaitable[AsyncChainSetup]],
) -> None:
    setup = await setup_provider(AsyncProfileAssumeRoleProvider(), profile_name=None)

    assert setup.resolvers == ()
    assert not setup.terminal


async def test_profile_without_role_arn_skips(
    setup_provider: Callable[..., Awaitable[AsyncChainSetup]],
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config({"default": {"region": "us-east-1"}})
    setup = await setup_provider(
        AsyncProfileAssumeRoleProvider(),
        config_file=config_file,
        profile_name="default",
    )

    assert setup.resolvers == ()
    assert not setup.terminal


async def test_registers_terminal_resolver_for_role_arn(
    setup_provider: Callable[..., Awaitable[AsyncChainSetup]],
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {
            "default": {"role_arn": ROLE_ARN, "source_profile": "base"},
            "base": {
                "aws_access_key_id": "akid",
                "aws_secret_access_key": "secret",
            },
        }
    )
    setup = await setup_provider(
        AsyncProfileAssumeRoleProvider(),
        config_file=config_file,
        profile_name="default",
    )

    assert setup.terminal
    assert len(setup.resolvers) == 1
    assert isinstance(
        setup.resolvers[0].resolver, AsyncProfileAssumeRoleCredentialsResolver
    )


async def test_registered_resolver_records_role_chain_feature_ids(
    setup_provider: Callable[..., Awaitable[AsyncChainSetup]],
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {
            "default": {"role_arn": ROLE_ARN, "source_profile": "base"},
            "base": {
                "aws_access_key_id": "akid",
                "aws_secret_access_key": "secret",
            },
        }
    )
    setup = await setup_provider(
        AsyncProfileAssumeRoleProvider(),
        config_file=config_file,
        profile_name="default",
    )

    assert setup.resolvers[0].feature_ids == (
        AwsFeatureId.CREDENTIALS_PROFILE_SOURCE_PROFILE,
        AwsFeatureId.CREDENTIALS_PROFILE,
        AwsFeatureId.CREDENTIALS_STS_ASSUME_ROLE,
    )
