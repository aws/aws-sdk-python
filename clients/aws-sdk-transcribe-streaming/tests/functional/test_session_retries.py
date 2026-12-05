# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""The medical scribe test's wait on the account's limits, with a stubbed session and a fake clock."""

import asyncio
import logging
import random

import pytest
from aws_sdk_transcribe_streaming.models import (
    BadRequestException,
    LimitExceededException,
)
from smithy_core.exceptions import CallError

from ..integration import retry_session

JOB_LIMIT_MESSAGE = (
    "You have exceeded the limit to submit post-stream analytics jobs."
    " Please try again later."
)
THROTTLE_MESSAGE = (
    "Unknown error for operation com.amazonaws.transcribestreaming"
    "#StartMedicalScribeStream - status: 400 - id: "
    "com.amazonaws.transcribestreaming#ThrottlingException"
)


class FakeClock:
    """A clock that moves only when ``sleep`` is called or a session runs."""

    def __init__(self) -> None:
        self.now = 0.0
        self.sleeps: list[float] = []

    def __call__(self) -> float:
        return self.now

    async def sleep(self, delay: float) -> None:
        self.sleeps.append(delay)
        self.now += delay


class Sessions:
    """A session that raises or returns each outcome in turn, then repeats the last one.

    Each call moves the clock by ``duration``, the time that one session takes.
    """

    def __init__(
        self, clock: FakeClock, *outcomes: Exception | str, duration: float = 0.0
    ) -> None:
        self._clock = clock
        self._outcomes = outcomes
        self._duration = duration
        self.count = 0

    async def __call__(self) -> str:
        outcome = self._outcomes[min(self.count, len(self._outcomes) - 1)]
        self.count += 1
        self._clock.now += self._duration
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


async def test_retries_the_job_limit_with_growing_waits() -> None:
    """Two job limit errors and then a success make 3 sessions, waiting 5 s and 10 s."""
    clock = FakeClock()
    run = Sessions(
        clock,
        LimitExceededException(message=JOB_LIMIT_MESSAGE),
        LimitExceededException(message=JOB_LIMIT_MESSAGE),
        "session-id",
    )

    result = await retry_session(run, sleep=clock.sleep, clock=clock, rand=lambda: 1.0)

    assert result == "session-id"
    assert run.count == 3
    assert clock.sleeps == [5.0, 10.0]


async def test_logs_each_wait(caplog: pytest.LogCaptureFixture) -> None:
    """Each wait is visible as a warning."""
    clock = FakeClock()
    run = Sessions(clock, LimitExceededException(message=JOB_LIMIT_MESSAGE), "id")

    with caplog.at_level(logging.WARNING):
        await retry_session(run, sleep=clock.sleep, clock=clock, rand=lambda: 1.0)

    assert [r.levelno for r in caplog.records] == [logging.WARNING]
    assert JOB_LIMIT_MESSAGE in caplog.records[0].getMessage()


async def test_runs_once_without_an_error() -> None:
    """A session that succeeds runs once and does not wait."""
    clock = FakeClock()
    run = Sessions(clock, "session-id")

    assert await retry_session(run, sleep=clock.sleep, clock=clock) == "session-id"
    assert run.count == 1
    assert clock.sleeps == []


async def test_raises_the_job_limit_error_at_the_deadline() -> None:
    """A job limit that never frees ends at 1500 s exactly, with the service's error."""
    clock = FakeClock()
    error = LimitExceededException(message=JOB_LIMIT_MESSAGE)
    run = Sessions(clock, error)

    with pytest.raises(LimitExceededException) as caught:
        await retry_session(run, sleep=clock.sleep, clock=clock, rand=lambda: 1.0)

    # 5 + 10 + 20 + 40 + 23 * 60 = 1455, so the last wait is clamped to the 45 s left.
    assert clock.sleeps == [5.0, 10.0, 20.0, 40.0, *[60.0] * 23, 45.0]
    assert clock.now == 1500
    assert run.count == 29
    assert caught.value is error
    assert "29 attempts" in "".join(caught.value.__notes__)


async def test_the_deadline_counts_the_time_of_each_session() -> None:
    """Sessions of 8 s each use up the same 1500 s as the waits."""
    clock = FakeClock()
    run = Sessions(
        clock, LimitExceededException(message=JOB_LIMIT_MESSAGE), duration=8.0
    )

    with pytest.raises(LimitExceededException):
        await retry_session(run, sleep=clock.sleep, clock=clock, rand=lambda: 1.0)

    # 25 sessions of 8 s and waits of 5 + 10 + 20 + 40 + 20 * 60 + 25 = 1300 s reach
    # 1500 s, and the 26th session ends at 1508 s.
    assert clock.sleeps[-1] == 25.0
    assert sum(clock.sleeps) == 1300
    assert run.count == 26
    assert clock.now == 1508


async def test_raises_the_role_error_after_300_s() -> None:
    """A BadRequestException, a role that Transcribe cannot assume yet, is retried for 300 s."""
    clock = FakeClock()
    run = Sessions(clock, BadRequestException(message="cannot assume the role"))

    with pytest.raises(BadRequestException):
        await retry_session(run, sleep=clock.sleep, clock=clock, rand=lambda: 1.0)

    # 5 + 10 + 20 + 40 + 3 * 60 = 255, so the last wait is clamped to the 45 s left.
    assert clock.sleeps == [5.0, 10.0, 20.0, 40.0, 60.0, 60.0, 60.0, 45.0]
    assert clock.now == 300


async def test_raises_the_role_error_at_once_after_300_s() -> None:
    """A BadRequestException after 300 s of job limit waits is raised at once."""
    clock = FakeClock()
    run = Sessions(
        clock,
        *[LimitExceededException(message=JOB_LIMIT_MESSAGE)] * 10,
        BadRequestException(message="bad request"),
    )

    with pytest.raises(BadRequestException):
        await retry_session(run, sleep=clock.sleep, clock=clock, rand=lambda: 1.0)

    # 10 waits: 5 + 10 + 20 + 40 + 6 * 60 = 435 s, then the 11th session raises.
    assert clock.now == 435
    assert run.count == 11


async def test_retries_a_throttle() -> None:
    """An unmodeled ThrottlingException, a plain CallError, is retried."""
    clock = FakeClock()
    run = Sessions(clock, CallError(THROTTLE_MESSAGE), "session-id")

    result = await retry_session(run, sleep=clock.sleep, clock=clock, rand=lambda: 1.0)

    assert result == "session-id"
    assert clock.sleeps == [5.0]


@pytest.mark.parametrize(
    "error",
    [
        ValueError("other"),
        CallError(
            "Unknown error for operation com.amazonaws.transcribestreaming"
            "#StartMedicalScribeStream - status: 500"
        ),
    ],
)
async def test_raises_another_error_at_once(error: Exception) -> None:
    """An error that is not a limit, a throttle or the role error is raised after 1 session."""
    clock = FakeClock()
    run = Sessions(clock, error)

    with pytest.raises(type(error)) as caught:
        await retry_session(run, sleep=clock.sleep, clock=clock)

    assert caught.value is error
    assert run.count == 1
    assert clock.sleeps == []


async def test_waits_are_jittered() -> None:
    """Two random sources wait different sequences, each wait inside its full jitter range."""
    sequences: list[list[float]] = []
    for seed in (1, 2):
        clock = FakeClock()
        run = Sessions(clock, LimitExceededException(message=JOB_LIMIT_MESSAGE))
        with pytest.raises(LimitExceededException):
            await retry_session(
                run, sleep=clock.sleep, clock=clock, rand=random.Random(seed).random
            )
        caps = [min(5.0 * 2**n, 60.0) for n in range(len(clock.sleeps))]
        # The last wait may be clamped to the time left before the deadline.
        assert all(0 <= s <= c for s, c in zip(clock.sleeps, caps, strict=True))
        assert len(set(clock.sleeps)) == len(clock.sleeps)
        sequences.append(clock.sleeps)

    assert sequences[0][:5] != sequences[1][:5]


async def test_a_session_that_hangs_ends_with_a_timeout() -> None:
    """A session that never returns is cut off by the per-session timeout."""
    clock = FakeClock()
    count = 0

    async def hang() -> str:
        nonlocal count
        count += 1
        await asyncio.Event().wait()
        return "never"

    async with asyncio.timeout(5):
        with pytest.raises(TimeoutError):
            await retry_session(
                hang, sleep=clock.sleep, clock=clock, session_timeout=0.05
            )

    assert count == 1
    assert clock.sleeps == []
