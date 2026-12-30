# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import os
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING

from smithy_aws_core.business_metrics import AwsFeatureId
from smithy_aws_core.config import AwsConfigOverrides
from smithy_aws_core.config.merged_config import MergedConfig
from smithy_aws_core.identity import (
    AWSCredentialsIdentity,
    AWSCredentialsResolver,
    AWSIdentityProperties,
    StaticCredentialsResolver,
)
from smithy_aws_core.identity.chain import StandardProvider
from smithy_aws_core.identity.chain.provider import ChainIdentityProvider, ChainSetup
from smithy_core.auth import NoAuthResolver
from smithy_core.interfaces.identity import IdentityResolver
from smithy_core.program import run_program
from smithy_core.retries import StandardRetryStrategy
from smithy_http.interfaces import HTTPClient

from ._assume_role import (
    STATIC_SOURCE_FEATURE_IDS,
    AssumeRoleConfigurationError,
    AssumeRolePlan,
    CredentialSource,
    ProfileSource,
    StaticSource,
    assume_role_input,
    default_session_name,
    find_provider,
    first_resolver,
    identity_from_response,
    plan_profile,
    profile_mfa,
    require_provider,
    resolve_sts_region,
    role_feature_ids,
    validate_mfa,
    validate_profile,
)
from ._web_identity import (
    DEFAULT_ROLE_SESSION_NAME,
    UnusedCredentialsResolver,
    WebIdentityConfigurationError,
    fetch_web_identity_credentials,
    read_token,
)

if TYPE_CHECKING:
    from aws_sdk_sts.client import STSClient

__all__ = (
    "AssumeRoleConfigurationError",
    "AssumeRoleCredentialsResolver",
    "ProfileAssumeRoleCredentialsResolver",
    "WebIdentityConfigurationError",
    "WebIdentityCredentialsResolver",
)

_CHAIN_PROVIDER_ENTRY_POINT_GROUP = "smithy_aws_core.identity.chain_providers"


class AssumeRoleCredentialsResolver(
    IdentityResolver[AWSCredentialsIdentity, AWSIdentityProperties]
):
    """Resolves credentials with an STS AssumeRole call."""

    def __init__(
        self,
        *,
        source_resolver: AWSCredentialsResolver,
        role_arn: str,
        role_session_name: str | None = None,
        external_id: str | None = None,
        duration_seconds: int | None = None,
        serial_number: str | None = None,
        token_code_provider: Callable[[str], str] | None = None,
        region: str | None = None,
        http_client: HTTPClient | None = None,
    ) -> None:
        validate_mfa(serial_number, token_code_provider)
        self._source_resolver = source_resolver
        self._role_arn = role_arn
        self._role_session_name = role_session_name or default_session_name()
        self._external_id = external_id
        self._duration_seconds = duration_seconds
        self._serial_number = serial_number
        self._token_code_provider = token_code_provider
        self._region = region or resolve_sts_region(error=AssumeRoleConfigurationError)
        self._http_client = http_client
        self._credentials: AWSCredentialsIdentity | None = None
        self._client: STSClient | None = None
        self._refresh_lock = threading.Lock()

    def get_identity(
        self,
        *,
        properties: AWSIdentityProperties,
    ) -> AWSCredentialsIdentity:
        """Return cached credentials if valid, otherwise call STS AssumeRole."""
        if self._credentials is not None and not self._credentials.is_expired:
            return self._credentials

        with self._refresh_lock:
            if self._credentials is not None and not self._credentials.is_expired:
                return self._credentials
            self._credentials = self._assume_role()
            return self._credentials

    def _assume_role(self) -> AWSCredentialsIdentity:
        from aws_sdk_sts.client import STSClient
        from aws_sdk_sts.config import STSConfig

        overrides: AwsConfigOverrides = {
            "aws_credentials_identity_resolver": self._source_resolver,
            "region": self._region,
        }
        if self._client is None and self._http_client is not None:
            # CAUTION: never closed, since closing it would close the caller's transport.
            overrides["transport"] = self._http_client
            self._client = STSClient(config=STSConfig.resolve(**overrides))
        if self._client is not None:
            return self._call(self._client)
        with STSClient(config=STSConfig.resolve(**overrides)) as client:
            return self._call(client)

    def _call(self, client: STSClient) -> AWSCredentialsIdentity:
        response = client.assume_role(
            assume_role_input(
                role_arn=self._role_arn,
                role_session_name=self._role_session_name,
                external_id=self._external_id,
                duration_seconds=self._duration_seconds,
                serial_number=self._serial_number,
                token_code=self._token_code(),
            )
        )
        return identity_from_response(response)

    def _token_code(self) -> str | None:
        # A new code is requested for every call.
        if self._serial_number is None or self._token_code_provider is None:
            return None
        return self._token_code_provider(self._serial_number)


class ProfileAssumeRoleCredentialsResolver(
    IdentityResolver[AWSCredentialsIdentity, AWSIdentityProperties]
):
    """Resolves credentials from a profile-based AssumeRole configuration."""

    def __init__(
        self,
        *,
        profile_name: str,
        config_file: MergedConfig,
        token_code_provider: Callable[[str], str] | None = None,
        region_override: str | None = None,
        http_client: HTTPClient | None = None,
    ) -> None:
        validate_profile(config_file, profile_name)
        self._profile_name = profile_name
        self._config_file = config_file
        self._token_code_provider = token_code_provider
        self._region = region_override or resolve_sts_region(
            config_file=config_file,
            profile_name=profile_name,
            error=AssumeRoleConfigurationError,
        )
        self._http_client = http_client
        self._delegate: AssumeRoleCredentialsResolver | None = None
        self._feature_ids: tuple[AwsFeatureId, ...] = ()
        self._setup_lock = threading.Lock()

    def get_identity(
        self,
        *,
        properties: AWSIdentityProperties,
    ) -> AWSCredentialsIdentity:
        """Create delegate resolver if needed, then fetch assume role credentials."""
        return self._get_delegate().get_identity(properties=properties)

    def _role_chain_feature_ids(self) -> tuple[AwsFeatureId, ...]:
        """Build the role chain if needed, and return the features recorded for it.

        The features cover every resolver in the chain, including the source
        providers'. The credential chain provider calls this when it adds the
        resolver, since the chain records its resolvers' features on the caller's
        request.
        """
        self._get_delegate()
        return self._feature_ids

    def _get_delegate(self) -> AssumeRoleCredentialsResolver:
        if self._delegate is None:
            with self._setup_lock:
                if self._delegate is None:
                    self._delegate = self._create_delegate()
        return self._delegate

    def _create_delegate(self) -> AssumeRoleCredentialsResolver:
        delegate, self._feature_ids = self._build_assume_role(
            plan_profile(self._config_file, self._profile_name)
        )
        return delegate

    def _find_provider(self, slot: StandardProvider) -> ChainIdentityProvider | None:
        return find_provider(_CHAIN_PROVIDER_ENTRY_POINT_GROUP, slot)

    def _build_assume_role(
        self, plan: AssumeRolePlan
    ) -> tuple[AssumeRoleCredentialsResolver, tuple[AwsFeatureId, ...]]:
        serial_number, token_code_provider = profile_mfa(
            plan, self._token_code_provider
        )
        source_resolver, source_feature_ids = self._build_source(plan.source)
        resolver = AssumeRoleCredentialsResolver(
            source_resolver=source_resolver,
            role_arn=plan.role_arn,
            role_session_name=plan.role_session_name,
            external_id=plan.external_id,
            duration_seconds=plan.duration_seconds,
            serial_number=serial_number,
            token_code_provider=token_code_provider,
            region=self._region,
            http_client=self._http_client,
        )
        return resolver, role_feature_ids(plan.source, source_feature_ids)

    def _build_source(
        self, source: StaticSource | CredentialSource | ProfileSource | AssumeRolePlan
    ) -> tuple[AWSCredentialsResolver, tuple[AwsFeatureId, ...]]:
        match source:
            case StaticSource(identity=identity):
                return StaticCredentialsResolver(identity), STATIC_SOURCE_FEATURE_IDS
            case CredentialSource():
                provider = require_provider(self._find_provider(source.slot), source)
                setup = ChainSetup(
                    region_override=self._region, http_client=self._http_client
                )
                setup.set_current_provider(provider)
                provider.setup(AWSCredentialsIdentity, setup)
                named = first_resolver(setup.resolvers, source)
                return named, named.feature_ids
            case ProfileSource():
                provider = require_provider(self._find_provider(source.slot), source)
                # The provider reads the source profile the way it reads an active
                # profile, so it gets the config file and the profile's name.
                setup = ChainSetup(
                    config_file=self._config_file,
                    profile_name=source.profile_name,
                    region_override=self._region,
                    http_client=self._http_client,
                )
                setup.set_current_provider(provider)
                provider.setup(AWSCredentialsIdentity, setup)
                named = first_resolver(setup.resolvers, source)
                return named, named.feature_ids
            case AssumeRolePlan():
                return self._build_assume_role(source)


class WebIdentityCredentialsResolver(
    IdentityResolver[AWSCredentialsIdentity, AWSIdentityProperties]
):
    """Resolves credentials with an STS AssumeRoleWithWebIdentity call.

    The OIDC token is read from ``web_identity_token_file`` each time the credentials
    are refreshed, so a token that is rotated on disk is picked up.

    :param role_arn: The ARN of the role to assume.
    :param web_identity_token_file: The path of the file that contains the OIDC
        token. A relative path is relative to the process's working directory.
    :param role_session_name: The name of the role session. When it isn't set, a
        name generated once per process is used.
    :param region: The region of the STS endpoint to call. When it isn't set, it's
        taken from ``AWS_REGION`` or ``AWS_DEFAULT_REGION``.
    :param http_client: The HTTP client to call STS with.
    :raises WebIdentityConfigurationError: If no region is passed or set in the
        environment.
    """

    def __init__(
        self,
        *,
        role_arn: str,
        web_identity_token_file: str | os.PathLike[str],
        role_session_name: str | None = None,
        region: str | None = None,
        http_client: HTTPClient | None = None,
    ) -> None:
        self._role_arn = role_arn
        self._web_identity_token_file = Path(web_identity_token_file)
        self._role_session_name = role_session_name or DEFAULT_ROLE_SESSION_NAME
        self._region = region or resolve_sts_region(error=WebIdentityConfigurationError)
        self._http_client = http_client
        self._credentials: AWSCredentialsIdentity | None = None
        self._client: STSClient | None = None
        self._refresh_lock = threading.Lock()
        # Wait between attempts the same way the SDK's standard retry strategy does.
        self._backoff = StandardRetryStrategy().backoff_strategy

    def get_identity(
        self,
        *,
        properties: AWSIdentityProperties,
    ) -> AWSCredentialsIdentity:
        """Return cached credentials if valid, otherwise call STS for new ones."""
        # Read the cache once: invalidate() can clear it from another thread.
        credentials = self._credentials
        if credentials is not None and not credentials.is_expired:
            return credentials

        with self._refresh_lock:
            if self._credentials is not None and not self._credentials.is_expired:
                return self._credentials
            self._credentials = self._assume_role_with_web_identity()
            return self._credentials

    def invalidate(self) -> None:
        """Discard the cached credentials so the next call fetches new ones."""
        with self._refresh_lock:
            self._credentials = None

    def _assume_role_with_web_identity(self) -> AWSCredentialsIdentity:
        from aws_sdk_sts.client import STSClient
        from aws_sdk_sts.config import STSConfig

        overrides: AwsConfigOverrides = {
            "region": self._region,
            "aws_credentials_identity_resolver": UnusedCredentialsResolver(),
        }
        # The call must be unsigned. The generated STS auth resolver doesn't
        # recognize the operation, so it would otherwise be signed.
        auth_scheme_resolver = NoAuthResolver()
        if self._client is None and self._http_client is not None:
            # CAUTION: never closed, since closing it would close the caller's transport.
            overrides["transport"] = self._http_client
            self._client = STSClient(
                config=STSConfig.resolve(
                    **overrides, auth_scheme_resolver=auth_scheme_resolver
                )
            )
        if self._client is not None:
            return self._call(self._client)
        with STSClient(
            config=STSConfig.resolve(
                **overrides, auth_scheme_resolver=auth_scheme_resolver
            )
        ) as client:
            return self._call(client)

    def _call(self, client: STSClient) -> AWSCredentialsIdentity:
        return run_program(
            fetch_web_identity_credentials(
                read_token=read_token,
                call_sts=client.assume_role_with_web_identity,
                sleep=time.sleep,
                backoff=self._backoff,
                web_identity_token_file=self._web_identity_token_file,
                role_arn=self._role_arn,
                role_session_name=self._role_session_name,
            )
        )
