# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Fixtures for the IAM integration tests."""

from collections.abc import AsyncIterator, Iterator
from contextlib import AsyncExitStack
from dataclasses import dataclass, field
from typing import cast

import pytest
from aws_sdk_iam.aio.client import AsyncIAMClient
from dual_mode import MODES, Mode, open_client

from . import create_async_client, create_sync_client, delete_entities


@dataclass
class Cleanup:
    """Names of the users and roles a test created, removed at teardown."""

    users: list[str] = field(default_factory=lambda: [])
    roles: list[str] = field(default_factory=lambda: [])


@pytest.fixture(params=MODES)
def mode(request: pytest.FixtureRequest) -> Mode:
    return cast(Mode, request.param)


@pytest.fixture
async def iam(mode: Mode) -> AsyncIterator[AsyncIAMClient]:
    async with AsyncExitStack() as stack:
        yield await open_client(stack, mode, create_async_client, create_sync_client)


@pytest.fixture
def cleanup() -> Iterator[Cleanup]:
    """Deletes every registered user and role, using the sync client so teardown needs no event loop."""
    created = Cleanup()
    try:
        yield created
    finally:
        with create_sync_client() as client:
            delete_entities(client, created.users, created.roles)
