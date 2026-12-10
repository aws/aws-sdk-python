#  Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
#  SPDX-License-Identifier: Apache-2.0

# pyright: reportPrivateUsage=false
import logging
from collections.abc import Callable, Mapping
from itertools import combinations

import pytest
from aws_credentials_sso import SsoConfigurationError
from aws_credentials_sso._config import is_sso_profile, profile_config, token_config
from aws_credentials_sts._assume_role import _is_sso_profile
from smithy_aws_core.config.merged_config import MergedConfig

from .conftest import ACCOUNT_ID, ROLE_NAME, SESSION_NAME, SSO_REGION, START_URL

VALID_SESSION = {"sso_region": SSO_REGION, "sso_start_url": START_URL}
VALID_PROFILE = {
    "sso_session": SESSION_NAME,
    "sso_account_id": ACCOUNT_ID,
    "sso_role_name": ROLE_NAME,
}


def test_full_valid_profile_resolves(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {"test": {**VALID_PROFILE, "region": "eu-west-1"}},
        {SESSION_NAME: VALID_SESSION},
    )

    config = profile_config(config_file=config_file, profile_name="test")

    assert config is not None
    assert config.account_id == ACCOUNT_ID
    assert config.role_name == ROLE_NAME
    assert config.session.session_name == SESSION_NAME
    # The SSO region is independent of the profile's general region.
    assert config.session.sso_region == SSO_REGION
    assert config.session.sso_start_url == START_URL


def test_matching_values_on_profile_and_session_are_accepted(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config(
        {"test": {**VALID_PROFILE, **VALID_SESSION}}, {SESSION_NAME: VALID_SESSION}
    )

    assert profile_config(config_file=config_file, profile_name="test") is not None


@pytest.mark.parametrize(
    ("profile", "sso_sessions"),
    [
        pytest.param({"region": "us-west-2"}, {}, id="non-sso-profile"),
        # A profile with only sso_session is for bearer-token clients, not for
        # credentials, so it's left to later sources.
        pytest.param(
            {"sso_session": SESSION_NAME},
            {SESSION_NAME: VALID_SESSION},
            id="session-without-account-or-role",
        ),
        pytest.param(
            {"region": "us-west-2"},
            {SESSION_NAME: VALID_SESSION},
            id="session-not-referenced",
        ),
    ],
)
def test_non_sso_profiles_are_skipped(
    merged_config: Callable[..., MergedConfig],
    profile: Mapping[str, str],
    sso_sessions: Mapping[str, Mapping[str, str]],
) -> None:
    config_file = merged_config({"test": profile}, sso_sessions)

    assert not is_sso_profile(config_file, "test")
    assert profile_config(config_file=config_file, profile_name="test") is None


def test_missing_config_or_profile_is_skipped(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config({"test": VALID_PROFILE}, {SESSION_NAME: VALID_SESSION})

    assert profile_config(config_file=None, profile_name="test") is None
    assert profile_config(config_file=config_file, profile_name=None) is None
    assert profile_config(config_file=config_file, profile_name="other") is None
    assert token_config(config_file=None, profile_name="test") is None
    assert token_config(config_file=config_file, profile_name=None) is None
    assert token_config(config_file=config_file, profile_name="other") is None


LEGACY_PROFILE = {
    "sso_account_id": ACCOUNT_ID,
    "sso_role_name": ROLE_NAME,
    **VALID_SESSION,
}


@pytest.mark.parametrize(
    "read",
    [
        pytest.param(profile_config, id="credentials"),
        pytest.param(token_config, id="token"),
    ],
)
def test_legacy_sso_profile_is_skipped_with_a_debug_log(
    merged_config: Callable[..., MergedConfig],
    caplog: pytest.LogCaptureFixture,
    read: Callable[..., object],
) -> None:
    # The legacy format (no sso_session) isn't supported. Like the other new SDKs,
    # the profile is treated as having no SSO configuration rather than as an
    # error, so a chain can fall through to its later sources.
    config_file = merged_config({"test": LEGACY_PROFILE})

    with caplog.at_level(logging.DEBUG, logger="aws_credentials_sso"):
        result = read(config_file=config_file, profile_name="test")

    assert result is None
    assert not is_sso_profile(config_file, "test")
    assert len(caplog.records) == 1
    assert caplog.records[0].levelno == logging.DEBUG
    assert "legacy SSO format" in caplog.records[0].getMessage()
    assert "'test'" in caplog.records[0].getMessage()


@pytest.mark.parametrize(
    "profile",
    [
        pytest.param({"region": "us-west-2"}, id="plain"),
        # Region and start URL alone don't make an SSO profile in any format, so
        # there is nothing to explain.
        pytest.param(VALID_SESSION, id="region-and-start-url-only"),
    ],
)
def test_non_sso_profile_is_skipped_silently(
    merged_config: Callable[..., MergedConfig],
    caplog: pytest.LogCaptureFixture,
    profile: Mapping[str, str],
) -> None:
    config_file = merged_config({"test": profile})

    with caplog.at_level(logging.DEBUG, logger="aws_credentials_sso"):
        assert profile_config(config_file=config_file, profile_name="test") is None
        assert token_config(config_file=config_file, profile_name="test") is None

    assert caplog.records == []


def test_token_config_needs_only_the_session(
    merged_config: Callable[..., MergedConfig],
) -> None:
    # A bearer-token client needs no account or role, just the sso-session.
    config_file = merged_config(
        {"test": {"sso_session": SESSION_NAME}}, {SESSION_NAME: VALID_SESSION}
    )

    session = token_config(config_file=config_file, profile_name="test")

    assert session is not None
    assert session.session_name == SESSION_NAME
    assert session.sso_region == SSO_REGION
    assert session.sso_start_url == START_URL
    # The same profile is not an SSO *credentials* profile.
    assert profile_config(config_file=config_file, profile_name="test") is None


def test_token_config_reads_the_session_of_a_credentials_profile(
    merged_config: Callable[..., MergedConfig],
) -> None:
    config_file = merged_config({"test": VALID_PROFILE}, {SESSION_NAME: VALID_SESSION})

    session = token_config(config_file=config_file, profile_name="test")

    assert session is not None
    assert session.session_name == SESSION_NAME


def test_token_config_ignores_sso_settings_on_the_profile(
    merged_config: Callable[..., MergedConfig],
) -> None:
    # For a token, sso_region and sso_start_url on the profile
    # itself are ignored; the sso-session's values are used.
    config_file = merged_config(
        {
            "test": {
                "sso_session": SESSION_NAME,
                "sso_region": "eu-west-1",
                "sso_start_url": "https://other.awsapps.com/start",
            }
        },
        {SESSION_NAME: VALID_SESSION},
    )

    session = token_config(config_file=config_file, profile_name="test")

    assert session is not None
    assert session.sso_region == SSO_REGION
    assert session.sso_start_url == START_URL


@pytest.mark.parametrize(
    ("sso_sessions", "match"),
    [
        pytest.param({}, "sso-session 'admin' is not defined", id="session-missing"),
        pytest.param(
            {SESSION_NAME: {"sso_start_url": START_URL}},
            "must set both 'sso_region' and 'sso_start_url'",
            id="only-start-url",
        ),
        pytest.param(
            {SESSION_NAME: {"sso_region": SSO_REGION}},
            "must set both 'sso_region' and 'sso_start_url'",
            id="only-region",
        ),
    ],
)
def test_token_config_rejects_an_invalid_session(
    merged_config: Callable[..., MergedConfig],
    sso_sessions: Mapping[str, Mapping[str, str]],
    match: str,
) -> None:
    config_file = merged_config({"test": {"sso_session": SESSION_NAME}}, sso_sessions)

    with pytest.raises(SsoConfigurationError, match=match):
        token_config(config_file=config_file, profile_name="test")


@pytest.mark.parametrize(
    ("profile", "sso_sessions", "match"),
    [
        pytest.param(
            {"sso_session": SESSION_NAME, "sso_account_id": ACCOUNT_ID},
            {SESSION_NAME: VALID_SESSION},
            "sso_role_name",
            id="missing-role-name",
        ),
        pytest.param(
            {"sso_session": SESSION_NAME, "sso_role_name": ROLE_NAME},
            {SESSION_NAME: VALID_SESSION},
            "sso_account_id",
            id="missing-account-id",
        ),
        pytest.param(
            {**VALID_PROFILE, "sso_session": "dev"},
            {SESSION_NAME: VALID_SESSION},
            "sso-session 'dev' is not defined",
            id="session-must-exist",
        ),
        pytest.param(
            VALID_PROFILE,
            {SESSION_NAME: {"sso_start_url": START_URL}},
            "must set both 'sso_region' and 'sso_start_url'",
            id="only-start-url",
        ),
        pytest.param(
            VALID_PROFILE,
            {SESSION_NAME: {"sso_region": SSO_REGION}},
            "must set both 'sso_region' and 'sso_start_url'",
            id="only-region",
        ),
        pytest.param(
            {**VALID_PROFILE, "sso_region": "eu-west-1"},
            {SESSION_NAME: VALID_SESSION},
            "sets 'sso_region' to 'eu-west-1'",
            id="region-differs-from-session",
        ),
        pytest.param(
            {**VALID_PROFILE, "sso_start_url": "https://other.awsapps.com/start"},
            {SESSION_NAME: VALID_SESSION},
            "sets 'sso_start_url'",
            id="start-url-differs-from-session",
        ),
    ],
)
def test_invalid_sso_profiles_raise(
    merged_config: Callable[..., MergedConfig],
    profile: Mapping[str, str],
    sso_sessions: Mapping[str, Mapping[str, str]],
    match: str,
) -> None:
    config_file = merged_config({"test": profile}, sso_sessions)

    assert is_sso_profile(config_file, "test")
    with pytest.raises(SsoConfigurationError, match=match):
        profile_config(config_file=config_file, profile_name="test")


_SSO_KEYS = {
    "sso_session": SESSION_NAME,
    "sso_account_id": ACCOUNT_ID,
    "sso_role_name": ROLE_NAME,
    "sso_start_url": START_URL,
    "sso_region": SSO_REGION,
}


@pytest.mark.parametrize(
    "profile",
    [
        *(
            {key: _SSO_KEYS[key] for key in keys}
            for size in range(len(_SSO_KEYS) + 1)
            for keys in combinations(_SSO_KEYS, size)
        ),
        {**VALID_PROFILE, "sso_session": ""},
    ],
)
def test_assume_role_claims_the_same_sso_profiles(
    merged_config: Callable[..., MergedConfig], profile: dict[str, str]
) -> None:
    # aws-credentials-sts can't import this package, so it keeps its own copy of
    # the rule for source_profile.
    config_file = merged_config({"test": profile}, {SESSION_NAME: VALID_SESSION})

    assert _is_sso_profile(config_file, "test") == is_sso_profile(config_file, "test")
