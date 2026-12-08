# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Fixtures for the Kinesis integration tests.

The session ``stream`` is created and torn down with the sync client, so it
never depends on an event loop. ``kinesis`` is parametrized over both client
modes.
"""

import asyncio
from collections.abc import AsyncIterator, Iterator
from contextlib import AsyncExitStack
from typing import cast

import pytest
from aws_sdk_kinesis.aio.client import AsyncKinesisClient
from aws_sdk_kinesis.client import KinesisClient
from aws_sdk_kinesis.models import (
    CreateStreamInput,
    DeleteStreamInput,
    DescribeStreamSummaryInput,
    DescribeStreamSummaryOutput,
    ListShardsInput,
    ListShardsOutput,
    ResourceInUseException,
    ResourceNotFoundException,
    StreamMode,
    StreamModeDetails,
)
from dual_mode import MODES, Mode, open_client
from waiters import WaiterSettings, wait_until

from . import create_async_client, create_sync_client, unique_stream_name

# Create and delete take tens of seconds.
SLOW_TIMEOUT_SECONDS = 300
# The modeled stream waiters start at 10 seconds between attempts and back off to 120.
STREAM_WAITER_SETTINGS: WaiterSettings = {
    "max_wait_time": SLOW_TIMEOUT_SECONDS,
    "min_delay": 2.0,
    "max_delay": 15.0,
}


@pytest.fixture(scope="session")
def stream() -> Iterator[str]:
    """An on-demand stream, ACTIVE, shared by every test in the session."""
    name = unique_stream_name()
    with create_sync_client() as client:
        client.create_stream(
            CreateStreamInput(
                stream_name=name,
                stream_mode_details=StreamModeDetails(stream_mode=StreamMode.ON_DEMAND),
                tags={"Purpose": "IntegTest"},
            )
        )
        try:
            # StreamExists fails on ResourceNotFoundException, which DescribeStream can
            # return until a new stream is visible, so wait out that window first.
            asyncio.run(_wait_until_visible(client, name))
            client.wait_until_stream_exists(stream_name=name, **STREAM_WAITER_SETTINGS)
            asyncio.run(_wait_until_shards_listed(client, name))
            yield name
        finally:
            client.delete_stream(
                DeleteStreamInput(stream_name=name, enforce_consumer_deletion=True)
            )
            client.wait_until_stream_not_exists(
                stream_name=name, **STREAM_WAITER_SETTINGS
            )


@pytest.fixture(params=MODES)
def mode(request: pytest.FixtureRequest) -> Mode:
    return cast(Mode, request.param)


@pytest.fixture
async def kinesis(mode: Mode) -> AsyncIterator[AsyncKinesisClient]:
    async with AsyncExitStack() as stack:
        yield await open_client(stack, mode, create_async_client, create_sync_client)


async def _wait_until_visible(client: KinesisClient, name: str) -> None:
    await wait_until(
        lambda: _describe(client, name),
        retry_on=(ResourceNotFoundException,),
        interval=2,
        timeout=SLOW_TIMEOUT_SECONDS,
    )


async def _describe(client: KinesisClient, name: str) -> DescribeStreamSummaryOutput:
    return client.describe_stream_summary(DescribeStreamSummaryInput(stream_name=name))


async def _wait_until_shards_listed(client: KinesisClient, name: str) -> None:
    # The ListShards pagination test needs more than one shard.
    await wait_until(
        lambda: _list_shards(client, name),
        done=lambda r: len(r.shards or []) > 1,
        retry_on=(ResourceNotFoundException, ResourceInUseException),
        interval=2,
        timeout=SLOW_TIMEOUT_SECONDS,
    )


async def _list_shards(client: KinesisClient, name: str) -> ListShardsOutput:
    return client.list_shards(ListShardsInput(stream_name=name))
