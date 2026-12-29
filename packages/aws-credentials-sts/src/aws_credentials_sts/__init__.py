# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
__version__ = "0.10.0"

from .providers import (
    ProfileAssumeRoleProvider,
    ProfileWebIdentityProvider,
    WebIdentityTokenEnvProvider,
)
from .resolvers import (
    AssumeRoleConfigurationError,
    AssumeRoleCredentialsResolver,
    ProfileAssumeRoleCredentialsResolver,
    WebIdentityConfigurationError,
    WebIdentityCredentialsResolver,
)

__all__ = (
    "AssumeRoleConfigurationError",
    "AssumeRoleCredentialsResolver",
    "ProfileAssumeRoleCredentialsResolver",
    "ProfileAssumeRoleProvider",
    "ProfileWebIdentityProvider",
    "WebIdentityConfigurationError",
    "WebIdentityCredentialsResolver",
    "WebIdentityTokenEnvProvider",
)
