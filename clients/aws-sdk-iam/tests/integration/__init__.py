# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Live IAM integration tests, written once and run in both sync and async modes."""

import uuid

from aws_sdk_iam.aio.client import AsyncIAMClient
from aws_sdk_iam.aio.config import AsyncIAMConfig
from aws_sdk_iam.client import IAMClient
from aws_sdk_iam.config import IAMConfig
from aws_sdk_iam.models import Tag
from waiters import WaiterSettings

REGION = "us-west-2"

# Lets an interrupted run's leftovers be found and removed.
NAME_PREFIX = "aws-sdk-python-integ-"

INTEG_TAG = Tag(key="Purpose", value="IntegTest")

# The modeled user and role waiters start at 1 second, as here, but back off to 120
# seconds between attempts; new entities show up sooner.
ENTITY_WAITER_SETTINGS: WaiterSettings = {
    "max_wait_time": 120.0,
    "min_delay": 1.0,
    "max_delay": 10.0,
}


def unique_name(infix: str = "") -> str:
    return f"{NAME_PREFIX}{infix}{uuid.uuid4().hex[:16]}"


async def create_async_client() -> AsyncIAMClient:
    config = await AsyncIAMConfig.resolve(region=REGION)
    return AsyncIAMClient(config=config)


def create_sync_client() -> IAMClient:
    config = IAMConfig.resolve(region=REGION)
    return IAMClient(config=config)
