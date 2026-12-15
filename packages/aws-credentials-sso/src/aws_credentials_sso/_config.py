# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""Profile rules shared by the sync and async resolvers and providers."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import TYPE_CHECKING

from smithy_aws_core.business_metrics import AwsFeatureId
from smithy_core.exceptions import SmithyError

if TYPE_CHECKING:
    from smithy_aws_core.config.merged_config import MergedConfig

logger = logging.getLogger(__name__)

CREDENTIALS_FEATURE_IDS: tuple[AwsFeatureId, ...] = (
    AwsFeatureId.CREDENTIALS_PROFILE_SSO,
    AwsFeatureId.CREDENTIALS_SSO,
)
"""The features recorded when SSO credentials from a profile authenticate a call.

A bearer token resolved from the same session records none: the feature IDs
describe credentials resolved from an SSO session.
"""

_SSO_SESSION = "sso_session"
_SSO_ACCOUNT_ID = "sso_account_id"
_SSO_ROLE_NAME = "sso_role_name"
_SSO_REGION = "sso_region"
_SSO_START_URL = "sso_start_url"


class SsoConfigurationError(SmithyError):
    """Raised when IAM Identity Center (SSO) credential configuration is invalid."""


@dataclass(frozen=True, kw_only=True)
class SsoSessionConfig:
    """The ``sso-session`` section a profile points at."""

    session_name: str
    sso_region: str
    sso_start_url: str


@dataclass(frozen=True, kw_only=True)
class SsoProfileConfig:
    """The resolver settings an SSO provider found during chain setup."""

    account_id: str
    role_name: str
    session: SsoSessionConfig


def is_sso_profile(config_file: MergedConfig | None, profile_name: str | None) -> bool:
    """Return whether the profile is configured for SSO credentials.

    A profile that names an ``sso_session`` and sets ``sso_account_id`` or
    ``sso_role_name`` belongs to the SSO credential provider, whether or not the
    rest of its configuration is valid. The legacy SSO profile format, which sets
    ``sso_account_id`` and ``sso_role_name`` without an ``sso_session``, is not
    supported and is not claimed, so the chain moves on to the next source.
    ``aws_credentials_sts._assume_role._is_sso_profile`` mirrors this rule for
    ``source_profile``; keep the two in step.
    """
    if config_file is None or profile_name is None:
        return False
    return config_file.get(profile_name, _SSO_SESSION) is not None and any(
        config_file.get(profile_name, key) is not None
        for key in (_SSO_ACCOUNT_ID, _SSO_ROLE_NAME)
    )


def profile_config(
    *, config_file: MergedConfig | None, profile_name: str | None
) -> SsoProfileConfig | None:
    """Read SSO settings from the active profile, if it's an SSO profile.

    Returns None when the profile isn't configured for SSO credentials, so the chain
    moves on to the next source.

    :raises SsoConfigurationError: If the profile is configured for SSO credentials
        but is incomplete, or if the ``sso-session`` it names is missing or invalid.
    """
    if config_file is None or profile_name is None:
        return None
    if not is_sso_profile(config_file, profile_name):
        _log_legacy_profile(config_file, profile_name)
        return None

    account_id = config_file.get(profile_name, _SSO_ACCOUNT_ID)
    role_name = config_file.get(profile_name, _SSO_ROLE_NAME)
    if account_id is None or role_name is None:
        raise SsoConfigurationError(
            f"Profile '{profile_name}' must set both '{_SSO_ACCOUNT_ID}' and "
            f"'{_SSO_ROLE_NAME}' to resolve SSO credentials."
        )

    session = token_config(config_file=config_file, profile_name=profile_name)
    if session is None:  # pragma: no cover  is_sso_profile checked sso_session.
        return None

    for key, value in (
        (_SSO_REGION, session.sso_region),
        (_SSO_START_URL, session.sso_start_url),
    ):
        profile_value = config_file.get(profile_name, key)
        if profile_value is not None and profile_value != value:
            raise SsoConfigurationError(
                f"Profile '{profile_name}' sets '{key}' to '{profile_value}', but its "
                f"sso-session '{session.session_name}' sets it to '{value}'."
            )

    return SsoProfileConfig(account_id=account_id, role_name=role_name, session=session)


def token_config(
    *, config_file: MergedConfig | None, profile_name: str | None
) -> SsoSessionConfig | None:
    """Read the ``sso-session`` the active profile names, for the token resolver.

    A profile needs only ``sso_session`` to provide a bearer token; the account and
    role settings are for credentials. Returns None when the profile names no
    session, so a token chain moves on to the next source.

    :raises SsoConfigurationError: If the ``sso-session`` the profile names is
        missing or invalid.
    """
    if config_file is None or profile_name is None:
        return None
    session_name = config_file.get(profile_name, _SSO_SESSION)
    if session_name is None:
        _log_legacy_profile(config_file, profile_name)
        return None
    return session_config(config_file, session_name)


def session_config(config_file: MergedConfig, session_name: str) -> SsoSessionConfig:
    """Read and validate the named ``sso-session`` section.

    :raises SsoConfigurationError: If the section is missing or lacks ``sso_region``
        or ``sso_start_url``.
    """
    section = config_file.get_sso_session(session_name)
    if section is None:
        raise SsoConfigurationError(
            f"The sso-session '{session_name}' is not defined in the config file."
        )
    sso_region = section.properties.get(_SSO_REGION)
    sso_start_url = section.properties.get(_SSO_START_URL)
    if not isinstance(sso_region, str) or not isinstance(sso_start_url, str):
        raise SsoConfigurationError(
            f"The sso-session '{session_name}' must set both '{_SSO_REGION}' and "
            f"'{_SSO_START_URL}'."
        )
    return SsoSessionConfig(
        session_name=session_name, sso_region=sso_region, sso_start_url=sso_start_url
    )


def _log_legacy_profile(config_file: MergedConfig, profile_name: str) -> None:
    """Explain, at debug level, why a legacy SSO profile was passed over.

    The legacy format puts ``sso_region`` and ``sso_start_url`` on the profile
    itself instead of in an ``sso-session`` section. New SDKs don't support it; the
    chain treats the profile as having no SSO configuration. A profile with only
    ``sso_region`` or ``sso_start_url`` isn't an SSO profile in any format, so it
    is passed over silently, as every SDK does.
    """
    if config_file.get(profile_name, _SSO_SESSION) is not None:
        return
    if not any(
        config_file.get(profile_name, key) is not None
        for key in (_SSO_ACCOUNT_ID, _SSO_ROLE_NAME)
    ):
        return
    logger.debug(
        "Profile '%s' uses the legacy SSO format without an 'sso_session', which "
        "is not supported; skipping it. Move 'sso_region' and 'sso_start_url' to an "
        "[sso-session] section, set 'sso_session' on the profile and run "
        "'aws sso login' again.",
        profile_name,
    )
