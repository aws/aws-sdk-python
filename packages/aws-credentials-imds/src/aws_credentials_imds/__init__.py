# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
__version__ = "0.5.0"

from .client import IMDSClient, IMDSConfig, IMDSConfigurationError, IMDSTokenCache
from .providers import Ec2InstanceMetadataProvider
from .resolvers import IMDSCredentialsResolver

__all__ = (
    "Ec2InstanceMetadataProvider",
    "IMDSClient",
    "IMDSConfig",
    "IMDSConfigurationError",
    "IMDSCredentialsResolver",
    "IMDSTokenCache",
)
