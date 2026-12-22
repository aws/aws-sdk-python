#  Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
#  SPDX-License-Identifier: Apache-2.0

# pyright: reportPrivateUsage=false
from collections.abc import Callable, Mapping

import pytest
from aws_credentials_sts._assume_role import (
    AssumeRoleConfigurationError,
    ProfileSource,
    _account_id_from_arn,
    is_assume_role_profile,
    plan_profile,
    profile_feature_ids,
    resolve_sts_region,
)
from smithy_aws_core.business_metrics import AwsFeatureId
from smithy_aws_core.config.file_parser import Section, StandardizedOutput
from smithy_aws_core.config.merged_config import MergedConfig
from smithy_aws_core.identity.chain import StandardProvider
from smithy_core.exceptions import SmithyError

ASSUMED_ROLE_ARN = "arn:aws:sts::123456789012:assumed-role/MyRole/session"
ROLE_ARN = "arn:aws:iam::123456789012:role/MyRole"
TOKEN_FILE = "/var/run/secrets/token"


@pytest.fixture
def merged_config() -> Callable[..., MergedConfig]:
    def _build(profiles: Mapping[str, Mapping[str, str]]) -> MergedConfig:
        sections = {
            name: Section(properties=dict(properties))
            for name, properties in profiles.items()
        }
        return MergedConfig(StandardizedOutput(profiles=sections), StandardizedOutput())

    return _build


@pytest.mark.parametrize(
    ("env_aws_region", "env_aws_default_region", "profile_region", "expected"),
    [
        ("us-west-2", "ap-south-1", "eu-west-1", "us-west-2"),
        (None, "ap-south-1", "eu-west-1", "ap-south-1"),
        (None, None, "eu-west-1", "eu-west-1"),
    ],
)
def test_resolve_sts_region(
    env_aws_region: str | None,
    env_aws_default_region: str | None,
    profile_region: str | None,
    expected: str,
    monkeypatch: pytest.MonkeyPatch,
    merged_config: Callable[..., MergedConfig],
) -> None:
    for name, value in (
        ("AWS_REGION", env_aws_region),
        ("AWS_DEFAULT_REGION", env_aws_default_region),
    ):
        if value is None:
            monkeypatch.delenv(name, raising=False)
        else:
            monkeypatch.setenv(name, value)

    config_file = merged_config(
        {"default": {"region": profile_region}} if profile_region else {}
    )

    resolved = resolve_sts_region(
        config_file=config_file,
        profile_name="default",
        error=AssumeRoleConfigurationError,
    )

    assert resolved == expected


def test_resolve_sts_region_without_region_raises(
    monkeypatch: pytest.MonkeyPatch,
    merged_config: Callable[..., MergedConfig],
) -> None:
    monkeypatch.delenv("AWS_REGION", raising=False)
    monkeypatch.delenv("AWS_DEFAULT_REGION", raising=False)

    class _Error(SmithyError):
        pass

    # STS has no default region, so the global endpoint is never used.
    with pytest.raises(_Error, match="No region is configured for STS"):
        resolve_sts_region(
            config_file=merged_config({"default": {"region": ""}}),
            profile_name="default",
            error=_Error,
        )


@pytest.mark.parametrize(
    "arn,expected",
    [
        (ASSUMED_ROLE_ARN, "123456789012"),
        ("arn:aws:sts:::assumed-role/MyRole/session", None),  # empty account field
        ("not-an-arn", None),  # too few segments
        (None, None),
    ],
)
def test_account_id_from_arn(arn: str | None, expected: str | None) -> None:
    assert _account_id_from_arn(arn) == expected


@pytest.mark.parametrize(
    ("profile", "expected"),
    [
        ({"role_arn": ROLE_ARN, "source_profile": "base"}, True),
        ({"role_arn": ROLE_ARN, "credential_source": "Environment"}, True),
        # Left to AssumeRole so it reports the missing source.
        ({"role_arn": ROLE_ARN}, True),
        # A web identity profile.
        ({"role_arn": ROLE_ARN, "web_identity_token_file": TOKEN_FILE}, False),
        (
            {
                "role_arn": ROLE_ARN,
                "web_identity_token_file": TOKEN_FILE,
                "source_profile": "base",
            },
            True,
        ),
        ({"web_identity_token_file": TOKEN_FILE}, False),
        # A blank token file counts as unset, so this is a role without a source.
        ({"role_arn": ROLE_ARN, "web_identity_token_file": ""}, True),
    ],
)
def test_is_assume_role_profile(
    profile: dict[str, str],
    expected: bool,
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config({"default": profile})

    assert is_assume_role_profile(config_file, "default") is expected


def test_web_identity_source_profile_is_reported_as_unsupported(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {
            "top": {"role_arn": ROLE_ARN, "source_profile": "wid"},
            "wid": {"role_arn": ROLE_ARN, "web_identity_token_file": TOKEN_FILE},
        }
    )

    # The source profile is a web identity profile, not an AssumeRole profile that
    # lacks a source, so the error doesn't suggest adding a source to it.
    with pytest.raises(
        AssumeRoleConfigurationError,
        match="Source profile 'wid' has no supported credential source",
    ):
        plan_profile(config_file, "top")


@pytest.mark.parametrize(
    "sso_profile",
    [
        pytest.param(
            {"sso_session": "dev", "sso_account_id": "123456789012"},
            id="account-id",
        ),
        pytest.param(
            {"sso_session": "dev", "sso_role_name": "Role"}, id="role-name-only"
        ),
    ],
)
def test_sso_source_profile_is_resolved_by_sso_provider(
    merged_config: Callable[..., MergedConfig], sso_profile: Mapping[str, str]
) -> None:
    config_file = merged_config(
        {"top": {"role_arn": ROLE_ARN, "source_profile": "sso"}, "sso": sso_profile}
    )

    plan = plan_profile(config_file, "top")

    # The SSO provider validates the profile itself, so an incomplete one is
    # still handed to it rather than reported here.
    assert plan.source == ProfileSource(
        profile_name="sso", slot=StandardProvider.PROFILE_SSO_SESSION
    )


@pytest.mark.parametrize(
    ("sso_profile", "hint"),
    [
        pytest.param(
            {
                "sso_account_id": "123456789012",
                "sso_role_name": "Role",
                "sso_region": "us-east-1",
                "sso_start_url": "https://my-sso-portal.awsapps.com/start",
            },
            "legacy SSO format",
            id="legacy-format",
        ),
        pytest.param(
            {"sso_session": "dev"},
            "neither 'sso_account_id' nor 'sso_role_name'",
            id="session-only",
        ),
    ],
)
def test_source_profile_without_sso_credentials_is_reported_as_unsupported(
    merged_config: Callable[..., MergedConfig],
    sso_profile: Mapping[str, str],
    hint: str,
) -> None:
    # The legacy SSO format (no sso_session) isn't supported, and a profile with
    # only an sso_session provides a token, not credentials. Neither is handed to
    # the SSO provider, matching aws_credentials_sso's own rule; the error says why.
    config_file = merged_config(
        {"top": {"role_arn": ROLE_ARN, "source_profile": "sso"}, "sso": sso_profile}
    )

    with pytest.raises(AssumeRoleConfigurationError) as exc_info:
        plan_profile(config_file, "top")

    message = str(exc_info.value)
    assert "Source profile 'sso' has no supported credential source" in message
    assert hint in message


def test_sso_source_profile_with_role_arn_assumes_role_first(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {
            "top": {"role_arn": ROLE_ARN, "source_profile": "mid"},
            "mid": {
                "role_arn": ROLE_ARN,
                "source_profile": "sso",
                "sso_session": "dev",
                "sso_account_id": "123456789012",
                "sso_role_name": "Role",
            },
            "sso": {
                "sso_session": "dev",
                "sso_account_id": "123456789012",
                "sso_role_name": "Role",
            },
        }
    )

    plan = plan_profile(config_file, "top")

    # As in the default chain, a profile's role assumption takes precedence over
    # its SSO settings.
    assert not isinstance(plan.source, ProfileSource)
    assert plan.source.source == ProfileSource(  # type: ignore[union-attr]
        profile_name="sso", slot=StandardProvider.PROFILE_SSO_SESSION
    )


STATIC = {"aws_access_key_id": "akid", "aws_secret_access_key": "secret"}
SSO = {"sso_session": "corp", "sso_account_id": "123456789012", "sso_role_name": "Dev"}


@pytest.mark.parametrize(
    ("profiles", "expected"),
    [
        pytest.param(
            {"dev": {"role_arn": ROLE_ARN, "source_profile": "base"}, "base": STATIC},
            "oni",
            id="static-source-profile",
        ),
        pytest.param(
            {"dev": {"role_arn": ROLE_ARN, "source_profile": "dev", **STATIC}},
            "oni",
            id="self-referencing-profile",
        ),
        pytest.param(
            {"dev": {"role_arn": ROLE_ARN, "source_profile": "base"}, "base": SSO},
            "orsi",
            id="sso-source-profile",
        ),
        pytest.param(
            {"dev": {"role_arn": ROLE_ARN, "credential_source": "Environment"}},
            "pgi",
            id="environment-credential-source",
        ),
        pytest.param(
            {"dev": {"role_arn": ROLE_ARN, "credential_source": "EcsContainer"}},
            "pzi",
            id="container-credential-source",
        ),
        pytest.param(
            {"dev": {"role_arn": ROLE_ARN, "credential_source": "Ec2InstanceMetadata"}},
            "p0i",
            id="imds-credential-source",
        ),
        pytest.param(
            {
                "dev": {"role_arn": ROLE_ARN, "source_profile": "base"},
                "base": {"role_arn": ROLE_ARN, "credential_source": "Environment"},
            },
            "opgi",
            id="role-chain",
        ),
        pytest.param(
            {"dev": {"role_arn": ROLE_ARN, "source_profile": "missing"}},
            "",
            id="invalid-profile",
        ),
    ],
)
def test_profile_feature_ids(
    merged_config: Callable[..., MergedConfig],
    profiles: Mapping[str, Mapping[str, str]],
    expected: str,
) -> None:
    feature_ids = profile_feature_ids(merged_config(profiles), "dev")

    assert feature_ids == tuple(AwsFeatureId(value) for value in expected)
