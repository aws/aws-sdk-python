# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Live KMS integration tests, written once and run in both sync and async modes."""

import uuid
from collections.abc import Awaitable, Callable

from aws_sdk_kms.aio.client import AsyncKMSClient
from aws_sdk_kms.aio.config import AsyncKMSConfig
from aws_sdk_kms.client import KMSClient
from aws_sdk_kms.config import KMSConfig
from aws_sdk_kms.models import NotFoundException
from waiters import wait_until

REGION = "us-west-2"

# Lets an interrupted run's leftovers be found and removed.
NAME_PREFIX = "aws-sdk-python-integ-"

# KMS is eventually consistent: a key that DescribeKey already shows as enabled can
# still be unknown to the host that serves the next call, usually for a few seconds.
NEW_KEY_INTERVAL = 2.0
NEW_KEY_TIMEOUT = 120.0


def unique_alias_name() -> str:
    return f"alias/{NAME_PREFIX}{uuid.uuid4().hex[:16]}"


async def retry_while_key_propagates[T](call: Callable[[], Awaitable[T]]) -> T:
    """Repeats ``call`` while KMS answers NotFoundException for the new key.

    Any other error is raised at once, and a key that never appears fails at the deadline.
    """
    return await wait_until(
        call,
        retry_on=(NotFoundException,),
        interval=NEW_KEY_INTERVAL,
        timeout=NEW_KEY_TIMEOUT,
    )


async def create_async_client() -> AsyncKMSClient:
    config = await AsyncKMSConfig.resolve(region=REGION)
    return AsyncKMSClient(config=config)


def create_sync_client() -> KMSClient:
    config = KMSConfig.resolve(region=REGION)
    return KMSClient(config=config)
