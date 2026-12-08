# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0


from pathlib import Path

from aws_sdk_bedrock_runtime.aio.client import AsyncBedrockRuntimeClient
from aws_sdk_bedrock_runtime.aio.config import AsyncBedrockRuntimeConfig
from smithy_aws_core.aio.config import AsyncAwsConfigOverrides
from recording import instrumented_async
from smithy_http.aio.interfaces import AsyncHTTPClient

MODEL_ID = "global.amazon.nova-2-lite-v1:0"
BIDIRECTIONAL_MODEL_ID = "amazon.nova-2-sonic-v1:0"
MESSAGE = "Who created the Python programming language?"
AUDIO_FILE = Path(__file__).parent / "assets" / "test.pcm"


async def create_bedrock_client(
    region: str, *, transport: AsyncHTTPClient | None = None
) -> AsyncBedrockRuntimeClient:
    """Helper to create an AsyncBedrockRuntimeClient for a given region."""
    overrides: AsyncAwsConfigOverrides = {
        "endpoint_uri": f"https://bedrock-runtime.{region}.amazonaws.com",
        "region": region,
    }
    if transport is not None:
        overrides["transport"] = transport
    return await instrumented_async(
        AsyncBedrockRuntimeClient(
            config=await AsyncBedrockRuntimeConfig.resolve(**overrides)
        )
    )
