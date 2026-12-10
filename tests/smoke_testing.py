# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
# pyright: strict

"""Gives the generated smoke tests a live client in both client modes."""

from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import AbstractContextManager, AsyncExitStack
from typing import Any, Protocol, cast

import pytest
from dual_mode import MODES, Mode, open_client


class _AsyncConfig(Protocol):
    @classmethod
    def resolve(cls, **fields: Any) -> Awaitable[Any]: ...


class _SyncConfig(Protocol):
    @classmethod
    def resolve(cls, **fields: Any) -> Any: ...


@pytest.fixture(params=MODES)
def mode(request: pytest.FixtureRequest) -> Mode:
    return cast(Mode, request.param)


def smoke_client_fixture[C](
    async_client: Callable[..., C],
    async_config: type[_AsyncConfig],
    sync_client: Callable[..., AbstractContextManager[Any]],
    sync_config: type[_SyncConfig],
) -> Any:
    """Build the ``smoke_client`` fixture, which makes a client from config fields."""

    @pytest.fixture
    async def smoke_client(mode: Mode) -> AsyncIterator[Callable[..., Awaitable[C]]]:
        async with AsyncExitStack() as stack:

            async def make(**fields: Any) -> C:
                async def create_async() -> C:
                    return async_client(config=await async_config.resolve(**fields))

                def create_sync() -> AbstractContextManager[Any]:
                    return sync_client(config=sync_config.resolve(**fields))

                return await open_client(stack, mode, create_async, create_sync)

            yield make

    return smoke_client
