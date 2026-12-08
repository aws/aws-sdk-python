# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

from aws_sdk_polly.aio.client import AsyncPollyClient
from aws_sdk_polly.aio.config import AsyncPollyConfig
from recording import instrumented_async
from smithy_aws_core.aio.config import AsyncAwsConfigOverrides
from smithy_http.aio.interfaces import AsyncHTTPClient

REGION = "us-east-1"
VOICE_ID = "Matthew"
ENGINE = "generative"
OUTPUT_FORMAT = "mp3"
SAMPLE_RATE = "24000"
TEST_TEXT = "Hello from the AWS SDK for Python v4 Polly integration tests."


async def create_polly_client(
    region: str, *, transport: AsyncHTTPClient | None = None
) -> AsyncPollyClient:
    """Helper to create an AsyncPollyClient for a given region."""
    overrides: AsyncAwsConfigOverrides = {
        "endpoint_uri": f"https://polly.{region}.amazonaws.com",
        "region": region,
    }
    if transport is not None:
        overrides["transport"] = transport
    return await instrumented_async(
        AsyncPollyClient(config=await AsyncPollyConfig.resolve(**overrides))
    )
