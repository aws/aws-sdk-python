# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

from pathlib import Path

from aws_sdk_transcribe_streaming.aio.client import AsyncTranscribeStreamingClient
from aws_sdk_transcribe_streaming.aio.config import AsyncTranscribeStreamingConfig
from recording import instrumented_async
from smithy_aws_core.aio.config import AsyncAwsConfigOverrides
from smithy_http.aio.interfaces import AsyncHTTPClient

AUDIO_FILE = Path(__file__).parent / "assets" / "test.wav"


async def create_transcribe_client(
    region: str, *, transport: AsyncHTTPClient | None = None
) -> AsyncTranscribeStreamingClient:
    """Helper to create an AsyncTranscribeStreamingClient for a given region."""
    overrides: AsyncAwsConfigOverrides = {
        "endpoint_uri": f"https://transcribestreaming.{region}.amazonaws.com",
        "region": region,
    }
    if transport is not None:
        overrides["transport"] = transport
    return await instrumented_async(
        AsyncTranscribeStreamingClient(
            config=await AsyncTranscribeStreamingConfig.resolve(**overrides)
        )
    )
