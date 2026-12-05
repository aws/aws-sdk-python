# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Live Kinesis integration tests, written once and run in both sync and async modes."""

import asyncio
import random
import re
import time
import uuid
from collections.abc import Callable, Iterator
from contextlib import contextmanager

from aws_sdk_kinesis.aio.client import AsyncKinesisClient
from aws_sdk_kinesis.aio.config import AsyncKinesisConfig
from aws_sdk_kinesis.client import KinesisClient
from aws_sdk_kinesis.config import KinesisConfig
from aws_sdk_kinesis.models import (
    CreateStreamInput,
    DeleteStreamInput,
    DescribeStreamSummaryInput,
    DescribeStreamSummaryOutput,
    LimitExceededException,
    ListShardsInput,
    ListShardsOutput,
    ResourceInUseException,
    ResourceNotFoundException,
    StreamMode,
    StreamModeDetails,
    StreamStatus,
)
from retries import retry_on_quota
from waiters import wait_until, wait_until_gone

REGION = "us-west-2"

# Lets an interrupted run's leftovers be found and removed.
STREAM_PREFIX = "aws-sdk-python-integ-"

# Create and delete take tens of seconds.
SLOW_TIMEOUT_SECONDS = 300

# The account allows five streams in CREATING or DELETING at a time, and runs that start
# together share it. One run holds a stream in those states only while its suite runs,
# which took 10 to 13 s in six logged runs, so 100 runs that start at once drain through
# the five places in about 100 * 13 / 5 = 260 s. The deadline leaves twice that with the
# waits rounded up. CreateStream and DeleteStream each get this deadline, so with the
# 300 s waits for ACTIVE, for the shards and for the deletion, the fixture can take up
# to 2100 s.
STREAM_LIMIT_DEADLINE_SECONDS = 600.0

# CreateStream and DeleteStream report each limit as a LimitExceededException, and only
# the message tells them apart. A wait clears two of them: the five streams in
# CREATING or DELETING, and the call rate of the account. The shard quota and the count
# of on-demand streams stay until streams are deleted, so they are raised at once.
_TRANSIENT_LIMIT = re.compile(
    r"simultaneously\s+be\s+in\s+CREATING\s+or\s+DELETING|^Rate exceeded for "
)


def unique_stream_name() -> str:
    return f"{STREAM_PREFIX}{uuid.uuid4().hex[:16]}"


async def create_async_client() -> AsyncKinesisClient:
    config = await AsyncKinesisConfig.resolve(region=REGION)
    return AsyncKinesisClient(config=config)


def create_sync_client() -> KinesisClient:
    config = KinesisConfig.resolve(region=REGION)
    return KinesisClient(config=config)


def is_stream_limit(error: Exception) -> bool:
    """Whether the error is a limit of the account that a wait clears."""
    return isinstance(error, LimitExceededException) and bool(
        _TRANSIENT_LIMIT.search(error.message)
    )


@contextmanager
def _stream(
    client: KinesisClient,
    name: str,
    *,
    sleep: Callable[[float], None] = time.sleep,
    clock: Callable[[], float] = time.monotonic,
    rand: Callable[[], float] = random.random,
    deadline: float = STREAM_LIMIT_DEADLINE_SECONDS,
) -> Iterator[str]:
    """Yield the name of an ACTIVE on-demand stream, and delete the stream on exit.

    CreateStream and DeleteStream wait out ``is_stream_limit`` up to ``deadline``
    seconds each.
    """
    retry_on_quota(
        lambda: client.create_stream(
            CreateStreamInput(
                stream_name=name,
                stream_mode_details=StreamModeDetails(stream_mode=StreamMode.ON_DEMAND),
                tags={"Purpose": "IntegTest"},
            )
        ),
        is_stream_limit,
        deadline=deadline,
        sleep=sleep,
        clock=clock,
        rand=rand,
    )
    try:
        asyncio.run(_wait_until_active_with_shards(client, name))
        yield name
    finally:
        try:
            retry_on_quota(
                lambda: client.delete_stream(
                    DeleteStreamInput(stream_name=name, enforce_consumer_deletion=True)
                ),
                is_stream_limit,
                deadline=deadline,
                sleep=sleep,
                clock=clock,
                rand=rand,
            )
        except Exception as e:
            e.add_note(
                f"The stream {name} was not deleted; it has the tag Purpose=IntegTest"
            )
            raise
        asyncio.run(_wait_until_deleted(client, name))


async def _wait_until_active_with_shards(client: KinesisClient, name: str) -> None:
    await wait_until(
        lambda: _describe(client, name),
        done=lambda r: (
            r.stream_description_summary.stream_status == StreamStatus.ACTIVE
        ),
        retry_on=(ResourceNotFoundException,),
        interval=2,
        timeout=SLOW_TIMEOUT_SECONDS,
    )
    await wait_until(
        lambda: _list_shards(client, name),
        done=lambda r: len(r.shards or []) > 1,
        retry_on=(ResourceNotFoundException, ResourceInUseException),
        interval=2,
        timeout=SLOW_TIMEOUT_SECONDS,
    )


async def _wait_until_deleted(client: KinesisClient, name: str) -> None:
    await wait_until_gone(
        lambda: _describe(client, name),
        gone_on=(ResourceNotFoundException,),
        interval=5,
        timeout=SLOW_TIMEOUT_SECONDS,
    )


async def _describe(client: KinesisClient, name: str) -> DescribeStreamSummaryOutput:
    return client.describe_stream_summary(DescribeStreamSummaryInput(stream_name=name))


async def _list_shards(client: KinesisClient, name: str) -> ListShardsOutput:
    return client.list_shards(ListShardsInput(stream_name=name))
