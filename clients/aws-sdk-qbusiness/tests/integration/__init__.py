# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

from aws_sdk_qbusiness.aio.client import AsyncQBusinessClient
from aws_sdk_qbusiness.aio.config import AsyncQBusinessConfig
from smithy_aws_core.aio.config import AsyncAwsConfigOverrides
from smithy_http.aio.interfaces import AsyncHTTPClient

REGION = "us-east-1"


async def create_qbusiness_client(
    region: str,
    *,
    transport: AsyncHTTPClient | None = None,
    max_attempts: int | None = None,
) -> AsyncQBusinessClient:
    """Helper to create an AsyncQBusinessClient for a given region."""
    overrides: AsyncAwsConfigOverrides = {
        "endpoint_uri": f"https://qbusiness.{region}.api.aws",
        "region": region,
    }
    if transport is not None:
        overrides["transport"] = transport
    if max_attempts is not None:
        overrides["max_attempts"] = max_attempts
    return AsyncQBusinessClient(config=await AsyncQBusinessConfig.resolve(**overrides))
