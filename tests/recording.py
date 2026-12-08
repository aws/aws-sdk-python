# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
# pyright: strict

"""Records integration tests against live services and plays them back offline.

A client's ``conftest.py`` imports ``recording_scope``, ``pytest_configure`` and
``pytest_runtest_makereport`` from here, and its test client factories pass each client
through ``instrumented`` or ``instrumented_async``.
"""

import hashlib
import os
import re
import uuid
from collections.abc import AsyncIterator, Generator, Iterator
from contextlib import AsyncExitStack, ExitStack, asynccontextmanager, contextmanager
from pathlib import Path
from typing import Any

import pytest
from smithy_test import instrument
from smithy_test.aio import instrument_async

try:
    import event_stream_recording  # noqa: F401  # pyright: ignore[reportUnusedImport]
except ImportError:
    # Only clients with event streams install smithy-aws-event-stream.
    pass

RECORDING = os.environ.get("SMITHY_PYTHON_TEST_MODE") == "record"

# Event streams can't be recorded, so these tests run against the live service in both modes.
live_only = pytest.mark.live_only


class Recording:
    """The recordings of one test, or of one longer-lived fixture."""

    def __init__(self, directory: Path) -> None:
        self.directory = directory
        self._clients: dict[str, int] = {}
        self._names = 0
        # A fresh salt per recording run keeps a run's names off resources that
        # another run, or the other client mode, may still be deleting.
        self._salt: str | None = None
        self._sync = ExitStack()
        self._async = AsyncExitStack()

    def instrument[C](self, client: C) -> C:
        """Record or play back a sync client."""
        self._sync.enter_context(
            instrument(client, path=self._path(client))  # pyright: ignore[reportArgumentType]
        )
        return client

    async def instrument_async[C](self, client: C) -> C:
        """Record or play back an async client."""
        recorder = await instrument_async(client, path=self._path(client))  # pyright: ignore[reportArgumentType]
        await self._async.enter_async_context(recorder)
        return client

    def unique(self, length: int) -> str:
        """Return hex that is new for each call, and that playback repeats from the recording."""
        if self._salt is None:
            self._salt = uuid.uuid4().hex if RECORDING else self._read_salt()
        self._names += 1
        seed = f"{self._salt}:{self._names}".encode()
        return hashlib.sha256(seed).hexdigest()[:length]

    def close(self, failed: bool) -> None:
        # A recorder writes nothing when its block raises, so a failed test leaves the
        # committed recording alone.
        error = _TestFailed() if failed else None
        self._sync.__exit__(type(error) if error else None, error, None)
        if RECORDING and not failed and self._salt is not None:
            self.directory.mkdir(parents=True, exist_ok=True)
            (self.directory / _SALT_FILE).write_text(self._salt + "\n")

    async def aclose(self, failed: bool) -> None:
        error = _TestFailed() if failed else None
        await self._async.__aexit__(type(error) if error else None, error, None)
        self.close(failed)

    def _read_salt(self) -> str:
        path = self.directory / _SALT_FILE
        if not path.exists():
            raise FileNotFoundError(f"{path} is missing. Record the test again.")
        return path.read_text().strip()

    def _path(self, client: object) -> Path:
        name = _client_name(client)
        count = self._clients.get(name, 0) + 1
        self._clients[name] = count
        return self.directory / (f"{name}.py" if count == 1 else f"{name}_{count}.py")


def instrumented[C](client: C) -> C:
    """Record or play back a sync client created while a test runs."""
    if not _scopes:
        return client
    return _scopes[-1].instrument(client)


async def instrumented_async[C](client: C) -> C:
    """Record or play back an async client created while a test runs."""
    if not _scopes:
        return client
    return await _scopes[-1].instrument_async(client)


def unique_hex(length: int = 16) -> str:
    """Return hex for a resource name that plays back the same as it was recorded."""
    if not _scopes:
        return uuid.uuid4().hex[:length]
    return _scopes[-1].unique(length)


@contextmanager
def recording(directory: Path) -> Iterator[Recording]:
    """Record a longer-lived sync fixture, such as a session resource, in ``directory``."""
    scope = Recording(directory)
    _scopes.append(scope)
    try:
        yield scope
    except BaseException:
        scope.close(failed=True)
        raise
    else:
        scope.close(failed=False)
    finally:
        _scopes.remove(scope)


@asynccontextmanager
async def recording_async(directory: Path) -> AsyncIterator[Recording]:
    """Record a longer-lived async fixture, such as a session resource, in ``directory``."""
    scope = Recording(directory)
    _scopes.append(scope)
    try:
        yield scope
    except BaseException:
        await scope.aclose(failed=True)
        raise
    else:
        await scope.aclose(failed=False)
    finally:
        _scopes.remove(scope)


@pytest.fixture(autouse=True)
async def recording_scope(request: pytest.FixtureRequest) -> AsyncIterator[None]:
    """Record or play back each client the test creates, in recordings/<test>/."""
    if request.node.get_closest_marker("live_only") is not None:
        yield
        return
    scope = Recording(Path(request.path).parent / "recordings" / _test_name(request))
    _scopes.append(scope)
    try:
        yield
    finally:
        _scopes.remove(scope)
        report: pytest.TestReport | None = getattr(request.node, "_call_report", None)
        await scope.aclose(failed=report is None or not report.passed)


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line(
        "markers", "live_only: runs against the live service, even in playback"
    )


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(
    item: pytest.Item, call: pytest.CallInfo[None]
) -> Generator[None, pytest.TestReport, pytest.TestReport]:
    report = yield
    if report.when == "call":
        setattr(item, "_call_report", report)
    return report


_SALT_FILE = "names.txt"

# A fixture stacks its scope on a test's, so clients go to the innermost one.
_scopes: list[Recording] = []


class _TestFailed(Exception):
    pass


def _test_name(request: pytest.FixtureRequest) -> str:
    """Name the recording after the test and its parameters, except the client mode.

    Both client modes share a recording, since playback answers by operation.
    """
    name = request.node.originalname
    callspec: Any = getattr(request.node, "callspec", None)
    if callspec is None:
        return name
    params: dict[str, Any] = callspec.params
    indices: dict[str, int] = callspec.indices
    parts = [
        str(value) if isinstance(value, (str, int, bool)) else str(indices[key])
        for key, value in params.items()
        if key != "mode"
    ]
    if not parts:
        return name
    return re.sub(r"[^A-Za-z0-9_.-]", "_", f"{name}__{'-'.join(parts)}")


def _client_name(client: object) -> str:
    # Matches smithy-test's own name, so a sync and an async client share a file.
    name = type(client).__name__.removeprefix("Async").removesuffix("Client")
    snake = re.sub(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])", "_", name)
    return snake.lower() or "client"
