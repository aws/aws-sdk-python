# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""IAM integration tests, written once and run in both sync and async modes."""

from aws_sdk_iam.aio.client import AsyncIAMClient
from aws_sdk_iam.aio.config import AsyncIAMConfig
from aws_sdk_iam.client import IAMClient
from aws_sdk_iam.config import IAMConfig
from aws_sdk_iam.models import Tag
from recording import instrumented, instrumented_async, unique_hex

REGION = "us-west-2"

# Lets an interrupted run's leftovers be found and removed.
NAME_PREFIX = "aws-sdk-python-integ-"

INTEG_TAG = Tag(key="Purpose", value="IntegTest")


def unique_name(infix: str = "") -> str:
    return f"{NAME_PREFIX}{infix}{unique_hex()}"


async def create_async_client() -> AsyncIAMClient:
    config = await AsyncIAMConfig.resolve(region=REGION)
    return await instrumented_async(AsyncIAMClient(config=config))


def create_sync_client() -> IAMClient:
    config = IAMConfig.resolve(region=REGION)
    return instrumented(IAMClient(config=config))
