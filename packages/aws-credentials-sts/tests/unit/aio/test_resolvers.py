#  Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
#  SPDX-License-Identifier: Apache-2.0

# pyright: reportPrivateUsage=false
from collections.abc import Awaitable, Callable, Mapping
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, patch

import pytest
from aws_credentials_sts import AssumeRoleConfigurationError
from aws_credentials_sts.aio.resolvers import (
    AsyncAssumeRoleCredentialsResolver,
    AsyncProfileAssumeRoleCredentialsResolver,
)
from aws_sdk_sts.models import (
    AssumedRoleUser,
    AssumeRoleOutput,
    Credentials,
)
from smithy_aws_core.aio.identity import AsyncStaticCredentialsResolver
from smithy_aws_core.aio.identity.chain.provider import (
    AsyncChainSetup,
    AsyncNamedResolver,
)
from smithy_aws_core.business_metrics import AwsFeatureId
from smithy_aws_core.config.file_parser import Section, StandardizedOutput
from smithy_aws_core.config.merged_config import MergedConfig
from smithy_aws_core.identity import AWSCredentialsIdentity
from smithy_aws_core.identity.chain import Standard, StandardProvider
from smithy_core.exceptions import SmithyIdentityError

ROLE_ARN = "arn:aws:iam::123456789012:role/MyRole"
SOURCE_ROLE_ARN = "arn:aws:iam::123456789012:role/SourceRole"
ASSUMED_ROLE_ARN = "arn:aws:sts::123456789012:assumed-role/MyRole/session"
ACCESS_KEY_ID = "test-access-key"
SECRET_ACCESS_KEY = "test-secret-key"
SESSION_TOKEN = "test-session-token"
SERIAL_NUMBER = "arn:aws:iam::123456789012:mfa/user"


class _FakeProvider:
    """A chain provider that adds a single static resolver during setup."""

    def __init__(self, resolver: AsyncStaticCredentialsResolver) -> None:
        self._resolver = resolver

    @property
    def name(self) -> str:
        return StandardProvider.ENVIRONMENT.canonical_name

    @property
    def ordering(self) -> Standard:
        return Standard(slot=StandardProvider.ENVIRONMENT)

    async def setup(self, identity_type: object, setup: AsyncChainSetup) -> None:
        setup.add_resolver(self._resolver)


@pytest.fixture
def merged_config() -> Callable[..., MergedConfig]:
    def _build(profiles: Mapping[str, Mapping[str, str]]) -> MergedConfig:
        sections = {
            name: Section(properties=dict(properties))
            for name, properties in profiles.items()
        }
        return MergedConfig(StandardizedOutput(profiles=sections), StandardizedOutput())

    return _build


def _future_expiry() -> datetime:
    return datetime.now(UTC) + timedelta(hours=1)


def _past_expiry() -> datetime:
    return datetime.now(UTC) - timedelta(hours=1)


def _valid_output(
    *, access_key_id: str = ACCESS_KEY_ID, expiration: datetime | None = None
) -> AssumeRoleOutput:
    """An AssumeRole response with valid credentials and assumed-role user."""
    return AssumeRoleOutput(
        credentials=Credentials(
            access_key_id=access_key_id,
            secret_access_key=SECRET_ACCESS_KEY,
            session_token=SESSION_TOKEN,
            expiration=expiration or _future_expiry(),
        ),
        assumed_role_user=AssumedRoleUser(assumed_role_id="id", arn=ASSUMED_ROLE_ARN),
    )


def _mock_sts_client(
    resolver: AsyncAssumeRoleCredentialsResolver, *responses: AssumeRoleOutput
) -> AsyncMock:
    """Attach a mock STS client returning one response per AssumeRole call."""
    client = AsyncMock()
    client.assume_role.side_effect = list(responses)
    resolver._client = client
    return client


# ---------------------------------------------------------------------------
# AsyncAssumeRoleCredentialsResolver
# ---------------------------------------------------------------------------


async def test_resolves_identity_from_assume_role() -> None:
    expiration = _future_expiry()
    resolver = AsyncAssumeRoleCredentialsResolver(
        source_resolver=AsyncMock(), role_arn=ROLE_ARN
    )
    _mock_sts_client(resolver, _valid_output(expiration=expiration))

    identity = await resolver.get_identity(properties={})

    assert identity.access_key_id == ACCESS_KEY_ID
    assert identity.secret_access_key == SECRET_ACCESS_KEY
    assert identity.session_token == SESSION_TOKEN
    assert identity.expiration == expiration
    assert identity.account_id == "123456789012"


async def test_missing_credentials_raises() -> None:
    resolver = AsyncAssumeRoleCredentialsResolver(
        source_resolver=AsyncMock(), role_arn=ROLE_ARN
    )
    _mock_sts_client(resolver, AssumeRoleOutput(credentials=None))

    with pytest.raises(SmithyIdentityError, match="did not contain credentials"):
        await resolver.get_identity(properties={})


async def test_valid_credentials_reused() -> None:
    resolver = AsyncAssumeRoleCredentialsResolver(
        source_resolver=AsyncMock(), role_arn=ROLE_ARN
    )
    sts_client = _mock_sts_client(
        resolver,
        _valid_output(access_key_id="test-access-key-1"),
        _valid_output(access_key_id="test-access-key-2"),
    )

    identity_one = await resolver.get_identity(properties={})
    identity_two = await resolver.get_identity(properties={})

    # The cached identity is returned without a second STS call.
    assert identity_one is identity_two
    assert sts_client.assume_role.call_count == 1


async def test_expired_credentials_refreshed() -> None:
    resolver = AsyncAssumeRoleCredentialsResolver(
        source_resolver=AsyncMock(), role_arn=ROLE_ARN
    )
    sts_client = _mock_sts_client(
        resolver,
        _valid_output(access_key_id="test-access-key-1", expiration=_past_expiry()),
        _valid_output(access_key_id="test-access-key-2"),
    )

    identity_one = await resolver.get_identity(properties={})
    identity_two = await resolver.get_identity(properties={})

    # The cached identity is refreshed with a second STS call.
    assert identity_one is not identity_two
    assert identity_one.access_key_id == "test-access-key-1"
    assert identity_two.access_key_id == "test-access-key-2"
    assert sts_client.assume_role.call_count == 2


async def test_assume_role_request_uses_role_arn() -> None:
    resolver = AsyncAssumeRoleCredentialsResolver(
        source_resolver=AsyncMock(),
        role_arn=ROLE_ARN,
        role_session_name="test-session-name",
    )
    sts_client = _mock_sts_client(resolver, _valid_output())

    await resolver.get_identity(properties={})

    request = sts_client.assume_role.call_args.args[0]
    assert request.role_arn == ROLE_ARN
    assert request.role_session_name == "test-session-name"


async def test_assume_role_request_forwards_external_id() -> None:
    resolver = AsyncAssumeRoleCredentialsResolver(
        source_resolver=AsyncMock(),
        role_arn=ROLE_ARN,
        external_id="my-external-id",
    )
    sts_client = _mock_sts_client(resolver, _valid_output())

    await resolver.get_identity(properties={})

    request = sts_client.assume_role.call_args.args[0]
    assert request.external_id == "my-external-id"


async def test_assume_role_request_forwards_duration_seconds() -> None:
    resolver = AsyncAssumeRoleCredentialsResolver(
        source_resolver=AsyncMock(),
        role_arn=ROLE_ARN,
        duration_seconds=3600,
    )
    sts_client = _mock_sts_client(resolver, _valid_output())

    await resolver.get_identity(properties={})

    request = sts_client.assume_role.call_args.args[0]
    assert request.duration_seconds == 3600


async def test_assume_role_request_forwards_mfa() -> None:
    token_code_provider = AsyncMock(return_value="123456")
    resolver = AsyncAssumeRoleCredentialsResolver(
        source_resolver=AsyncMock(),
        role_arn=ROLE_ARN,
        serial_number=SERIAL_NUMBER,
        token_code_provider=token_code_provider,
    )
    sts_client = _mock_sts_client(resolver, _valid_output())

    await resolver.get_identity(properties={})

    token_code_provider.assert_awaited_once_with(SERIAL_NUMBER)
    request = sts_client.assume_role.call_args.args[0]
    assert request.serial_number == SERIAL_NUMBER
    assert request.token_code == "123456"


async def test_assume_role_request_without_mfa() -> None:
    resolver = AsyncAssumeRoleCredentialsResolver(
        source_resolver=AsyncMock(), role_arn=ROLE_ARN
    )
    sts_client = _mock_sts_client(resolver, _valid_output())

    await resolver.get_identity(properties={})

    request = sts_client.assume_role.call_args.args[0]
    assert request.serial_number is None
    assert request.token_code is None


async def test_token_code_requested_for_each_refresh() -> None:
    token_code_provider = AsyncMock(side_effect=["111111", "222222"])
    resolver = AsyncAssumeRoleCredentialsResolver(
        source_resolver=AsyncMock(),
        role_arn=ROLE_ARN,
        serial_number=SERIAL_NUMBER,
        token_code_provider=token_code_provider,
    )
    sts_client = _mock_sts_client(
        resolver,
        _valid_output(expiration=_past_expiry()),
        _valid_output(),
    )

    await resolver.get_identity(properties={})
    await resolver.get_identity(properties={})

    # A refresh requests a new code.
    first, second = sts_client.assume_role.call_args_list
    assert first.args[0].token_code == "111111"
    assert second.args[0].token_code == "222222"


async def test_token_code_not_requested_for_cached_credentials() -> None:
    token_code_provider = AsyncMock(return_value="123456")
    resolver = AsyncAssumeRoleCredentialsResolver(
        source_resolver=AsyncMock(),
        role_arn=ROLE_ARN,
        serial_number=SERIAL_NUMBER,
        token_code_provider=token_code_provider,
    )
    _mock_sts_client(resolver, _valid_output())

    await resolver.get_identity(properties={})
    await resolver.get_identity(properties={})

    token_code_provider.assert_awaited_once_with(SERIAL_NUMBER)


@pytest.mark.parametrize(
    ("serial_number", "token_code_provider", "message"),
    [
        (SERIAL_NUMBER, None, "token_code_provider isn't"),
        (None, AsyncMock(return_value="123456"), "serial_number isn't"),
    ],
)
def test_mfa_requires_serial_number_and_token_code_provider(
    serial_number: str | None,
    token_code_provider: Callable[[str], Awaitable[str]] | None,
    message: str,
) -> None:
    with pytest.raises(AssumeRoleConfigurationError, match=message):
        AsyncAssumeRoleCredentialsResolver(
            source_resolver=AsyncMock(),
            role_arn=ROLE_ARN,
            serial_number=serial_number,
            token_code_provider=token_code_provider,
        )


async def test_role_session_name_generated_when_unset() -> None:
    resolver = AsyncAssumeRoleCredentialsResolver(
        source_resolver=AsyncMock(), role_arn=ROLE_ARN
    )
    sts_client = _mock_sts_client(resolver, _valid_output())

    await resolver.get_identity(properties={})

    request = sts_client.assume_role.call_args.args[0]
    assert request.role_session_name.startswith("aws-sdk-python-")


async def test_role_session_name_stable_across_refreshes() -> None:
    resolver = AsyncAssumeRoleCredentialsResolver(
        source_resolver=AsyncMock(), role_arn=ROLE_ARN
    )
    sts_client = _mock_sts_client(
        resolver,
        _valid_output(expiration=_past_expiry()),
        _valid_output(),
    )

    await resolver.get_identity(properties={})
    await resolver.get_identity(properties={})

    first, second = sts_client.assume_role.call_args_list
    assert first.args[0].role_session_name == second.args[0].role_session_name


def test_assume_role_region_from_argument_or_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AWS_REGION", "ap-south-1")
    passed = AsyncAssumeRoleCredentialsResolver(
        source_resolver=AsyncMock(), role_arn=ROLE_ARN, region="eu-west-1"
    )
    from_env = AsyncAssumeRoleCredentialsResolver(
        source_resolver=AsyncMock(), role_arn=ROLE_ARN
    )

    assert passed._region == "eu-west-1"
    assert from_env._region == "ap-south-1"


def test_assume_role_without_region_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("AWS_REGION")

    # STS has no default region, so the global endpoint is never used.
    with pytest.raises(AssumeRoleConfigurationError, match="No region"):
        AsyncAssumeRoleCredentialsResolver(
            source_resolver=AsyncMock(), role_arn=ROLE_ARN
        )


# ---------------------------------------------------------------------------
# AsyncProfileAssumeRoleCredentialsResolver
# ---------------------------------------------------------------------------


def test_missing_profile_raises(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config({"default": {"region": "us-east-1"}})

    with pytest.raises(
        AssumeRoleConfigurationError, match="Profile 'missing' does not exist"
    ):
        AsyncProfileAssumeRoleCredentialsResolver(
            profile_name="missing", config_file=config_file
        )


def test_profile_region_used_without_override(
    merged_config: Callable[..., MergedConfig], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("AWS_REGION")
    config_file = merged_config({"dev": {"role_arn": ROLE_ARN, "region": "eu-west-1"}})

    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="dev", config_file=config_file
    )

    assert resolver._region == "eu-west-1"


def test_profile_without_region_raises(
    merged_config: Callable[..., MergedConfig], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("AWS_REGION")
    config_file = merged_config({"dev": {"role_arn": ROLE_ARN}})

    with pytest.raises(AssumeRoleConfigurationError, match="No region"):
        AsyncProfileAssumeRoleCredentialsResolver(
            profile_name="dev", config_file=config_file
        )


async def test_source_profile_with_static_credentials(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {
            "role": {"role_arn": ROLE_ARN, "source_profile": "base"},
            "base": {
                "aws_access_key_id": "akid",
                "aws_secret_access_key": "secret",
            },
        }
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )

    delegate = await resolver._create_delegate()

    assert isinstance(delegate, AsyncAssumeRoleCredentialsResolver)
    assert delegate._role_arn == ROLE_ARN
    assert isinstance(delegate._source_resolver, AsyncStaticCredentialsResolver)
    identity = await delegate._source_resolver.get_identity(properties={})
    assert identity.access_key_id == "akid"
    assert identity.secret_access_key == "secret"


async def test_profile_duration_seconds_forwarded_to_delegate(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {
            "role": {
                "role_arn": ROLE_ARN,
                "source_profile": "base",
                "duration_seconds": "43200",
            },
            "base": {
                "aws_access_key_id": "akid",
                "aws_secret_access_key": "secret",
            },
        }
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )

    delegate = await resolver._create_delegate()

    assert delegate._duration_seconds == 43200


async def test_profile_invalid_duration_seconds_ignored(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {
            "role": {
                "role_arn": ROLE_ARN,
                "source_profile": "base",
                "duration_seconds": "not-a-number",
            },
            "base": {
                "aws_access_key_id": "akid",
                "aws_secret_access_key": "secret",
            },
        }
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )

    delegate = await resolver._create_delegate()

    assert delegate._duration_seconds is None


async def test_first_profile_credentials_ignored_in_favor_of_source(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {
            "role": {
                "role_arn": ROLE_ARN,
                "source_profile": "base",
                "aws_access_key_id": "ignored-akid",
                "aws_secret_access_key": "ignored-secret",
            },
            "base": {
                "aws_access_key_id": "akid",
                "aws_secret_access_key": "secret",
            },
        }
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )

    delegate = await resolver._create_delegate()

    assert isinstance(delegate._source_resolver, AsyncStaticCredentialsResolver)
    identity = await delegate._source_resolver.get_identity(properties={})
    assert identity.access_key_id == "akid"
    assert identity.secret_access_key == "secret"


async def test_nested_source_profile_role_chain(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {
            "role": {"role_arn": ROLE_ARN, "source_profile": "intermediate"},
            "intermediate": {
                "role_arn": SOURCE_ROLE_ARN,
                "source_profile": "base",
            },
            "base": {
                "aws_access_key_id": "akid",
                "aws_secret_access_key": "secret",
            },
        }
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )

    delegate = await resolver._create_delegate()

    # The outer role assumes via an inner AssumeRole resolver that itself
    # sources from the static base profile.
    assert isinstance(delegate, AsyncAssumeRoleCredentialsResolver)
    inner = delegate._source_resolver
    assert isinstance(inner, AsyncAssumeRoleCredentialsResolver)
    assert inner._role_arn == SOURCE_ROLE_ARN
    assert isinstance(inner._source_resolver, AsyncStaticCredentialsResolver)


async def test_profile_mfa_serial_sent_with_token_code(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {
            "role": {
                "role_arn": ROLE_ARN,
                "source_profile": "base",
                "mfa_serial": SERIAL_NUMBER,
            },
            "base": {
                "aws_access_key_id": "akid",
                "aws_secret_access_key": "secret",
            },
        }
    )
    token_code_provider = AsyncMock(return_value="123456")
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role",
        config_file=config_file,
        token_code_provider=token_code_provider,
    )
    delegate = await resolver._create_delegate()
    sts_client = _mock_sts_client(delegate, _valid_output())

    await delegate.get_identity(properties={})

    token_code_provider.assert_awaited_once_with(SERIAL_NUMBER)
    request = sts_client.assume_role.call_args.args[0]
    assert request.serial_number == SERIAL_NUMBER
    assert request.token_code == "123456"


async def test_profile_mfa_serial_without_token_code_provider_raises(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {
            "role": {
                "role_arn": ROLE_ARN,
                "source_profile": "base",
                "mfa_serial": SERIAL_NUMBER,
            },
            "base": {
                "aws_access_key_id": "akid",
                "aws_secret_access_key": "secret",
            },
        }
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )

    with pytest.raises(
        AssumeRoleConfigurationError, match="Profile 'role' sets 'mfa_serial'"
    ):
        await resolver.get_identity(properties={})


async def test_profile_token_code_provider_unused_without_mfa_serial(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {
            "role": {"role_arn": ROLE_ARN, "source_profile": "base"},
            "base": {
                "aws_access_key_id": "akid",
                "aws_secret_access_key": "secret",
            },
        }
    )
    token_code_provider = AsyncMock(return_value="123456")
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role",
        config_file=config_file,
        token_code_provider=token_code_provider,
    )
    delegate = await resolver._create_delegate()
    sts_client = _mock_sts_client(delegate, _valid_output())

    await delegate.get_identity(properties={})

    token_code_provider.assert_not_awaited()
    request = sts_client.assume_role.call_args.args[0]
    assert request.serial_number is None
    assert request.token_code is None


async def test_profile_role_chain_uses_each_profiles_mfa_serial(
    merged_config: Callable[..., MergedConfig],
) -> None:
    source_serial_number = "arn:aws:iam::123456789012:mfa/source-user"
    config_file = merged_config(
        {
            "role": {
                "role_arn": ROLE_ARN,
                "source_profile": "intermediate",
                "mfa_serial": SERIAL_NUMBER,
            },
            "intermediate": {
                "role_arn": SOURCE_ROLE_ARN,
                "source_profile": "base",
                "mfa_serial": source_serial_number,
            },
            "base": {
                "aws_access_key_id": "akid",
                "aws_secret_access_key": "secret",
            },
        }
    )
    token_code_provider = AsyncMock(return_value="123456")
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role",
        config_file=config_file,
        token_code_provider=token_code_provider,
    )

    delegate = await resolver._create_delegate()

    inner = delegate._source_resolver
    assert isinstance(inner, AsyncAssumeRoleCredentialsResolver)
    assert delegate._serial_number == SERIAL_NUMBER
    assert inner._serial_number == source_serial_number
    assert delegate._token_code_provider is token_code_provider
    assert inner._token_code_provider is token_code_provider


async def test_chain_terminates_at_static_credentials(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {
            "role": {"role_arn": ROLE_ARN, "source_profile": "middle"},
            "middle": {
                "aws_access_key_id": "akid",
                "aws_secret_access_key": "secret",
                "role_arn": SOURCE_ROLE_ARN,
                "source_profile": "base",
            },
            "base": {
                "aws_access_key_id": "unused-akid",
                "aws_secret_access_key": "unused-secret",
            },
        }
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )

    delegate = await resolver._create_delegate()

    assert delegate._role_arn == ROLE_ARN
    assert isinstance(delegate._source_resolver, AsyncStaticCredentialsResolver)
    identity = await delegate._source_resolver.get_identity(properties={})
    assert identity.access_key_id == "akid"
    assert identity.secret_access_key == "secret"


async def test_missing_source_profile_raises(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {"role": {"role_arn": ROLE_ARN, "source_profile": "ghost"}}
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )

    with pytest.raises(
        AssumeRoleConfigurationError, match="Source profile 'ghost' does not exist"
    ):
        await resolver._create_delegate()


async def test_source_profile_without_credentials_or_role_raises(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {
            "role": {"role_arn": ROLE_ARN, "source_profile": "base"},
            "base": {"region": "us-east-1"},
        }
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )

    with pytest.raises(
        match="Source profile 'base' has no supported credential source",
    ):
        await resolver._create_delegate()


async def test_circular_source_profile_raises(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {
            "a": {"role_arn": ROLE_ARN, "source_profile": "b"},
            "b": {"role_arn": SOURCE_ROLE_ARN, "source_profile": "a"},
        }
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="a", config_file=config_file
    )

    with pytest.raises(AssumeRoleConfigurationError, match="Circular"):
        await resolver._create_delegate()


async def test_circular_source_profile_with_static_credentials_raises(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {
            "a": {
                "aws_access_key_id": "akid",
                "aws_secret_access_key": "secret",
                "role_arn": ROLE_ARN,
                "source_profile": "b",
            },
            "b": {"role_arn": SOURCE_ROLE_ARN, "source_profile": "a"},
        }
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="a", config_file=config_file
    )

    with pytest.raises(
        match="Circular source_profile reference: a -> b -> a",
    ):
        await resolver._create_delegate()


async def test_self_referencing_profile_requires_static_credentials(
    merged_config: Callable[..., MergedConfig],
) -> None:
    # A profile whose source_profile points at itself but has no static keys.
    config_file = merged_config(
        {"role": {"role_arn": ROLE_ARN, "source_profile": "role"}}
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )

    with pytest.raises(
        match="Self-referencing profile 'role' must contain complete static credentials",
    ):
        await resolver._create_delegate()


async def test_self_referencing_profile_with_static_credentials(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {
            "role": {
                "role_arn": ROLE_ARN,
                "source_profile": "role",
                "aws_access_key_id": "akid",
                "aws_secret_access_key": "secret",
            }
        }
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )

    delegate = await resolver._create_delegate()

    assert isinstance(delegate._source_resolver, AsyncStaticCredentialsResolver)


async def test_missing_role_arn_raises(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config({"role": {"source_profile": "base"}})
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )

    with pytest.raises(
        AssumeRoleConfigurationError, match="Profile 'role' does not define role_arn"
    ):
        await resolver._create_delegate()


async def test_both_source_and_credential_source_raises(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {
            "role": {
                "role_arn": ROLE_ARN,
                "source_profile": "base",
                "credential_source": "Environment",
            }
        }
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )

    with pytest.raises(
        match="Profile 'role' cannot define both 'source_profile' and 'credential_source'",
    ):
        await resolver._create_delegate()


async def test_neither_source_nor_credential_source_raises(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config({"role": {"role_arn": ROLE_ARN}})
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )

    with pytest.raises(
        match="Profile 'role' must define either 'source_profile' or 'credential_source'",
    ):
        await resolver._create_delegate()


async def test_partial_static_credentials_raise(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {
            "role": {"role_arn": ROLE_ARN, "source_profile": "base"},
            "base": {"aws_access_key_id": "akid"},
        }
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )

    with pytest.raises(
        match="Profile 'base' contains partial credentials",
    ):
        await resolver._create_delegate()


async def test_unsupported_credential_source_raises(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {"role": {"role_arn": ROLE_ARN, "credential_source": "ProfileSso"}}
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )

    with pytest.raises(
        match="Unsupported 'credential_source': 'ProfileSso'",
    ):
        await resolver._create_delegate()


@pytest.mark.parametrize(
    "credential_source",
    ["Environment", "EcsContainer", "Ec2InstanceMetadata"],
)
async def test_credential_source_builds_resolver_from_provider(
    merged_config: Callable[..., MergedConfig],
    credential_source: str,
) -> None:
    config_file = merged_config(
        {"role": {"role_arn": ROLE_ARN, "credential_source": credential_source}}
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )
    static = AsyncStaticCredentialsResolver(
        AWSCredentialsIdentity(access_key_id="akid", secret_access_key="secret")
    )
    resolver._find_provider = lambda slot: _FakeProvider(static)  # type: ignore[assignment]

    delegate = await resolver._create_delegate()

    assert isinstance(delegate, AsyncAssumeRoleCredentialsResolver)
    assert isinstance(delegate._source_resolver, AsyncNamedResolver)
    assert delegate._source_resolver.resolver is static


async def test_credential_source_no_installed_provider_raises(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {"role": {"role_arn": ROLE_ARN, "credential_source": "Ec2InstanceMetadata"}}
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )
    resolver._find_provider = lambda slot: None  # type: ignore[assignment]

    with pytest.raises(
        match="No provider is installed for credential source 'Ec2InstanceMetadata'",
    ):
        await resolver._create_delegate()


async def test_credential_source_provider_registers_nothing_raises(
    merged_config: Callable[..., MergedConfig],
) -> None:
    class _EmptyProvider:
        async def setup(self, identity_type: object, setup: AsyncChainSetup) -> None:
            return None

    config_file = merged_config(
        {"role": {"role_arn": ROLE_ARN, "credential_source": "Environment"}}
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )
    resolver._find_provider = lambda slot: _EmptyProvider()  # type: ignore[assignment]

    with pytest.raises(
        match="'Environment' credential source is not configured",
    ):
        await resolver._create_delegate()


async def test_sso_source_profile_builds_resolver_from_provider(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {
            "role": {"role_arn": ROLE_ARN, "source_profile": "sso"},
            "sso": {
                "sso_session": "dev",
                "sso_account_id": "123456789012",
                "sso_role_name": "Role",
            },
        }
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file, region_override="eu-west-1"
    )
    static = AsyncStaticCredentialsResolver(
        AWSCredentialsIdentity(access_key_id="akid", secret_access_key="secret")
    )
    setups: list[AsyncChainSetup] = []

    class _RecordingProvider(_FakeProvider):
        async def setup(self, identity_type: object, setup: AsyncChainSetup) -> None:
            setups.append(setup)
            await super().setup(identity_type, setup)

    slots: list[StandardProvider] = []

    def find_provider(slot: StandardProvider) -> _RecordingProvider:
        slots.append(slot)
        return _RecordingProvider(static)

    resolver._find_provider = find_provider  # type: ignore[assignment]

    delegate = await resolver._create_delegate()

    assert slots == [StandardProvider.PROFILE_SSO_SESSION]
    # The SSO provider sees the source profile as the active one.
    assert setups[0].config_file is config_file
    assert setups[0].profile_name == "sso"
    assert setups[0].region_override == "eu-west-1"
    assert isinstance(delegate, AsyncAssumeRoleCredentialsResolver)
    assert isinstance(delegate._source_resolver, AsyncNamedResolver)
    assert delegate._source_resolver.resolver is static


async def test_sso_source_profile_no_installed_provider_raises(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {
            "role": {"role_arn": ROLE_ARN, "source_profile": "sso"},
            "sso": {"sso_session": "dev", "sso_account_id": "123456789012"},
        }
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )
    resolver._find_provider = lambda slot: None  # type: ignore[assignment]

    with pytest.raises(
        AssumeRoleConfigurationError,
        match="source profile 'sso'.*Install 'aws-credentials-sso'",
    ):
        await resolver._create_delegate()


async def test_sso_source_profile_provider_registers_nothing_raises(
    merged_config: Callable[..., MergedConfig],
) -> None:
    class _EmptyProvider:
        async def setup(self, identity_type: object, setup: AsyncChainSetup) -> None:
            return None

    config_file = merged_config(
        {
            "role": {"role_arn": ROLE_ARN, "source_profile": "sso"},
            "sso": {"sso_session": "dev", "sso_account_id": "123456789012"},
        }
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )
    resolver._find_provider = lambda slot: _EmptyProvider()  # type: ignore[assignment]

    with pytest.raises(
        AssumeRoleConfigurationError,
        match="Source profile 'sso' did not resolve credentials",
    ):
        await resolver._create_delegate()


async def test_get_identity_creates_and_reuses_delegate(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {
            "role": {"role_arn": ROLE_ARN, "source_profile": "base"},
            "base": {
                "aws_access_key_id": "akid",
                "aws_secret_access_key": "secret",
            },
        }
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )
    expected = AWSCredentialsIdentity(access_key_id="a", secret_access_key="s")
    delegate = AsyncMock()
    delegate.get_identity.return_value = expected

    resolver._create_delegate = AsyncMock()
    resolver._create_delegate.return_value = delegate

    first = await resolver.get_identity(properties={})
    second = await resolver.get_identity(properties={})

    assert first is expected
    assert second is expected
    # The delegate is built once and reused across calls.
    assert resolver._delegate is delegate
    assert delegate.get_identity.await_count == 2


class _FeatureProvider(_FakeProvider):
    """A fake chain provider whose resolver records the given features."""

    def __init__(
        self,
        resolver: AsyncStaticCredentialsResolver,
        feature_ids: tuple[AwsFeatureId, ...],
    ) -> None:
        super().__init__(resolver)
        self.feature_ids = feature_ids


def _static_resolver() -> AsyncStaticCredentialsResolver:
    return AsyncStaticCredentialsResolver(
        AWSCredentialsIdentity(access_key_id="akid", secret_access_key="secret")
    )


async def test_static_source_profile_feature_ids(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {
            "role": {"role_arn": ROLE_ARN, "source_profile": "base"},
            "base": {
                "aws_access_key_id": "akid",
                "aws_secret_access_key": "secret",
            },
        }
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )

    assert await resolver._role_chain_feature_ids() == (
        AwsFeatureId.CREDENTIALS_PROFILE_SOURCE_PROFILE,
        AwsFeatureId.CREDENTIALS_PROFILE,
        AwsFeatureId.CREDENTIALS_STS_ASSUME_ROLE,
    )


async def test_credential_source_feature_ids_include_source_providers(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {"role": {"role_arn": ROLE_ARN, "credential_source": "Environment"}}
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )
    resolver._find_provider = lambda slot: _FeatureProvider(  # type: ignore[assignment]
        _static_resolver(), (AwsFeatureId.CREDENTIALS_ENV_VARS,)
    )

    assert await resolver._role_chain_feature_ids() == (
        AwsFeatureId.CREDENTIALS_PROFILE_NAMED_PROVIDER,
        AwsFeatureId.CREDENTIALS_ENV_VARS,
        AwsFeatureId.CREDENTIALS_STS_ASSUME_ROLE,
    )


async def test_sso_source_profile_feature_ids_include_source_providers(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {
            "role": {"role_arn": ROLE_ARN, "source_profile": "sso"},
            "sso": {
                "sso_session": "dev",
                "sso_account_id": "123456789012",
                "sso_role_name": "Role",
            },
        }
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )
    resolver._find_provider = lambda slot: _FeatureProvider(  # type: ignore[assignment]
        _static_resolver(),
        (AwsFeatureId.CREDENTIALS_PROFILE_SSO, AwsFeatureId.CREDENTIALS_SSO),
    )

    assert await resolver._role_chain_feature_ids() == (
        AwsFeatureId.CREDENTIALS_PROFILE_SOURCE_PROFILE,
        AwsFeatureId.CREDENTIALS_PROFILE_SSO,
        AwsFeatureId.CREDENTIALS_SSO,
        AwsFeatureId.CREDENTIALS_STS_ASSUME_ROLE,
    )


async def test_role_chain_feature_ids_include_every_role(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {
            "role": {"role_arn": ROLE_ARN, "source_profile": "intermediate"},
            "intermediate": {
                "role_arn": SOURCE_ROLE_ARN,
                "credential_source": "Ec2InstanceMetadata",
            },
        }
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )
    resolver._find_provider = lambda slot: _FeatureProvider(  # type: ignore[assignment]
        _static_resolver(), (AwsFeatureId.CREDENTIALS_IMDS,)
    )

    assert await resolver._role_chain_feature_ids() == (
        AwsFeatureId.CREDENTIALS_PROFILE_SOURCE_PROFILE,
        AwsFeatureId.CREDENTIALS_PROFILE_NAMED_PROVIDER,
        AwsFeatureId.CREDENTIALS_IMDS,
        AwsFeatureId.CREDENTIALS_STS_ASSUME_ROLE,
    )


async def test_role_chain_built_once_for_feature_ids_and_identity(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {"role": {"role_arn": ROLE_ARN, "credential_source": "Environment"}}
    )
    resolver = AsyncProfileAssumeRoleCredentialsResolver(
        profile_name="role", config_file=config_file
    )
    slots: list[StandardProvider] = []

    def find_provider(slot: StandardProvider) -> _FeatureProvider:
        slots.append(slot)
        return _FeatureProvider(
            _static_resolver(), (AwsFeatureId.CREDENTIALS_ENV_VARS,)
        )

    resolver._find_provider = find_provider  # type: ignore[assignment]

    await resolver._role_chain_feature_ids()
    delegate = resolver._delegate
    assert delegate is not None
    _mock_sts_client(delegate, _valid_output())
    await resolver.get_identity(properties={})

    assert slots == [StandardProvider.ENVIRONMENT]
    assert resolver._delegate is delegate


async def test_default_sts_client_closed_after_call() -> None:
    resolver = AsyncAssumeRoleCredentialsResolver(
        source_resolver=AsyncMock(), role_arn=ROLE_ARN
    )
    with (
        patch("aws_sdk_sts.aio.config.AsyncSTSConfig.resolve", new_callable=AsyncMock),
        patch("aws_sdk_sts.aio.client.AsyncSTSClient") as client_cls,
    ):
        client = client_cls.return_value.__aenter__.return_value
        client.assume_role = AsyncMock(return_value=_valid_output())
        identity = await resolver.get_identity(properties={})

    assert identity.access_key_id == ACCESS_KEY_ID
    client_cls.return_value.__aexit__.assert_awaited_once()
    assert resolver._client is None


async def test_sts_client_with_caller_transport_kept_open() -> None:
    resolver = AsyncAssumeRoleCredentialsResolver(
        source_resolver=AsyncMock(), role_arn=ROLE_ARN, http_client=AsyncMock()
    )
    with (
        patch("aws_sdk_sts.aio.config.AsyncSTSConfig.resolve", new_callable=AsyncMock),
        patch("aws_sdk_sts.aio.client.AsyncSTSClient") as client_cls,
    ):
        client_cls.return_value.assume_role = AsyncMock(return_value=_valid_output())
        await resolver.get_identity(properties={})

    assert resolver._client is client_cls.return_value
    client_cls.return_value.__aexit__.assert_not_called()
    client_cls.return_value.close.assert_not_called()
