# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""smithy-python client integrations for the AWS SDK for Python clients.

Installing this package registers them in the ``smithy_python.integrations`` entry
point group, so ``smithy-python generate client`` applies them.
"""

from .package_files import AwsSdkPackageFilesIntegration
from .route53_id_prefix import Route53IdPrefixIntegration
from .s3_head_not_found import S3HeadNotFoundIntegration

__all__ = [
    "AwsSdkPackageFilesIntegration",
    "Route53IdPrefixIntegration",
    "S3HeadNotFoundIntegration",
]
