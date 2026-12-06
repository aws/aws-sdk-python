# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

from collections.abc import Callable
from typing import Any, cast

import pytest
from aws_sdk_connecthealth.aio.client import AsyncConnectHealthClient
from aws_sdk_connecthealth.models import (
    AccessDeniedException,
    ServiceQuotaExceededException,
    ValidationException,
)
from smithy_core.exceptions import CallError

from ..integration.conftest import _create_domain_within_limit

DOMAIN_NAME = "integ-test-connecthealth-domain-suffix"
WAVE_ERROR = (
    "Unknown error for operation com.amazonaws.connecthealth#CreateDomain"
    " - status: 400 - id: com.amazonaws.connecthealth#ValidationException"
    " - reason: 400"
)


def _wave_error() -> Exception:
    return CallError(WAVE_ERROR)


def _validation_exception() -> Exception:
    return ValidationException("x")


def _quota_exception() -> Exception:
    return ServiceQuotaExceededException("x")


class FakeClient:
    """Raises a new error of each refusal in turn, then returns the answer. With no
    answer, the last refusal repeats.
    """

    def __init__(
        self, refusals: list[Callable[[], Exception]], answer: object = None
    ) -> None:
        self._refusals = refusals
        self._answer = answer
        self.calls: list[dict[str, Any]] = []

    async def create_domain(self, **kwargs: Any) -> object:
        self.calls.append(kwargs)
        if len(self.calls) <= len(self._refusals):
            raise self._refusals[len(self.calls) - 1]()
        if self._answer is None:
            raise self._refusals[-1]()
        return self._answer


class FakeClock:
    def __init__(self) -> None:
        self.now = 0.0
        self.waits: list[float] = []

    def __call__(self) -> float:
        return self.now

    async def sleep(self, delay: float) -> None:
        self.waits.append(delay)
        self.now += delay


async def _create(client: FakeClient, clock: FakeClock, rand: float) -> Any:
    return await _create_domain_within_limit(
        cast(AsyncConnectHealthClient, client),
        DOMAIN_NAME,
        sleep=clock.sleep,
        clock=clock,
        rand=lambda: rand,
    )


@pytest.mark.parametrize(
    "refusal", [_wave_error, _validation_exception, _quota_exception]
)
async def test_domain_limit_is_waited_out(refusal: Callable[[], Exception]) -> None:
    answer = object()
    client = FakeClient([refusal] * 3, answer)
    clock = FakeClock()

    assert await _create(client, clock, 0.5) is answer

    assert len(client.calls) == 4
    assert clock.waits == [0.5, 1.0, 2.0]
    assert all(
        call == {"name": DOMAIN_NAME, "tags": {"Purpose": "IntegTest"}}
        for call in client.calls
    )


async def test_domain_limit_that_never_ends_raises_at_300_s() -> None:
    client = FakeClient([_wave_error])
    clock = FakeClock()

    with pytest.raises(CallError) as caught:
        await _create(client, clock, 1.0)

    assert caught.value.message == WAVE_ERROR
    assert clock.waits == [1.0, 2.0, 4.0, 8.0, 16.0, *[20.0] * 13, 9.0]
    assert clock.now == 300
    assert len(client.calls) == 20
    note = "".join(caught.value.__notes__)
    assert "domain limit" in note
    assert "20 calls" in note
    assert "300 s" in note


async def test_other_error_is_raised_at_once() -> None:
    client = FakeClient([lambda: AccessDeniedException("x")], object())
    clock = FakeClock()

    with pytest.raises(AccessDeniedException) as caught:
        await _create(client, clock, 1.0)

    assert len(client.calls) == 1
    assert clock.waits == []
    assert not hasattr(caught.value, "__notes__")
