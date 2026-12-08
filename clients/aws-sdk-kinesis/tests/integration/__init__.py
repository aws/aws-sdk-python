# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Kinesis integration tests, written once and run in both sync and async modes."""

from aws_sdk_kinesis.aio.client import AsyncKinesisClient
from aws_sdk_kinesis.aio.config import AsyncKinesisConfig
from aws_sdk_kinesis.client import KinesisClient
from aws_sdk_kinesis.config import KinesisConfig
from recording import instrumented, instrumented_async, unique_hex

REGION = "us-west-2"

# Lets an interrupted run's leftovers be found and removed.
STREAM_PREFIX = "aws-sdk-python-integ-"


def unique_stream_name() -> str:
    return f"{STREAM_PREFIX}{unique_hex()}"


async def create_async_client() -> AsyncKinesisClient:
    config = await AsyncKinesisConfig.resolve(region=REGION)
    return await instrumented_async(AsyncKinesisClient(config=config))


def create_sync_client() -> KinesisClient:
    config = KinesisConfig.resolve(region=REGION)
    return instrumented(KinesisClient(config=config))
