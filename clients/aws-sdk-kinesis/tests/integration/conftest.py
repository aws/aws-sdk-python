# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Fixtures for the Kinesis integration tests.

The session ``stream`` is created and torn down with the sync client, so it
never depends on an event loop. ``kinesis`` is parametrized over both client
modes.
"""

from collections.abc import AsyncIterator, Iterator
from contextlib import AsyncExitStack
from typing import cast

import pytest
from aws_sdk_kinesis.aio.client import AsyncKinesisClient
from dual_mode import MODES, Mode, open_client

from . import _stream, create_async_client, create_sync_client, unique_stream_name


@pytest.fixture(scope="session")
def stream() -> Iterator[str]:
    """An on-demand stream, ACTIVE, shared by every test in the session."""
    with create_sync_client() as client:
        with _stream(client, unique_stream_name()) as name:
            yield name


@pytest.fixture(params=MODES)
def mode(request: pytest.FixtureRequest) -> Mode:
    return cast(Mode, request.param)


@pytest.fixture
async def kinesis(mode: Mode) -> AsyncIterator[AsyncKinesisClient]:
    async with AsyncExitStack() as stack:
        yield await open_client(stack, mode, create_async_client, create_sync_client)
