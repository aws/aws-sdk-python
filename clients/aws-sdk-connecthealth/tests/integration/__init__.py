# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

from pathlib import Path
from typing import TYPE_CHECKING

import boto3
from botocore.config import Config
from aws_sdk_connecthealth.aio.client import AsyncConnectHealthClient
from aws_sdk_connecthealth.aio.config import AsyncConnectHealthConfig
from smithy_aws_core.aio.config import AsyncAwsConfigOverrides
from smithy_http.aio.interfaces import AsyncHTTPClient
from retries import connecthealth_retry_strategy

if TYPE_CHECKING:
    from types_boto3_s3 import S3Client

REGION = "us-east-1"
AUDIO_FILE = Path(__file__).parent / "assets" / "test.wav"

# (domain_id, subscription_id, output_s3_uri)
type ConnectHealthResources = tuple[str, str, str]


async def create_connecthealth_client(
    region: str, *, transport: AsyncHTTPClient | None = None
) -> AsyncConnectHealthClient:
    overrides: AsyncAwsConfigOverrides = {
        "endpoint_uri": f"https://health-agent.{region}.api.aws",
        "region": region,
        "retry_strategy": connecthealth_retry_strategy(),
    }
    if transport is not None:
        overrides["transport"] = transport
    return AsyncConnectHealthClient(
        config=await AsyncConnectHealthConfig.resolve(**overrides)
    )


# The retry setting of the boto3 clients of the Lex and Transcribe fixtures, explained in
# clients/aws-sdk-transcribe-streaming/tests/integration/__init__.py.
_RETRY_CONFIG = Config(retries={"mode": "standard", "total_max_attempts": 30})


def create_s3_client(session: boto3.Session) -> "S3Client":
    return session.client("s3", region_name=REGION, config=_RETRY_CONFIG)
