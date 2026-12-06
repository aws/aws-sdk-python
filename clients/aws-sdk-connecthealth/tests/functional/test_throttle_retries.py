# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""The integration tests' retry strategy and teardown, against Connect Health wire
responses and fake clients.
"""

import json
from collections.abc import AsyncIterator, Callable
from typing import Any, cast
from unittest.mock import AsyncMock, MagicMock

import pytest
from aws_sdk_connecthealth.models import SubscriptionStatus
from retries import ThrottleRetryStrategy
from smithy_core.aio.client import AsyncRequestPipeline
from smithy_core.exceptions import CallError
from smithy_test.aio import mock_async

from ..integration import ConnectHealthResources, conftest, create_connecthealth_client

JSON_HEADERS = {"content-type": "application/json"}
THROTTLE_HEADERS = {**JSON_HEADERS, "x-amzn-errortype": "TooManyRequestsException"}
VALIDATION_HEADERS = {**JSON_HEADERS, "x-amzn-errortype": "ValidationException"}
THROTTLE_BODY = json.dumps({"message": "Rate exceeded"})
# The text of the throttle that ended a build of the wave.
WAVE_THROTTLE = (
    "Unknown error for operation com.amazonaws.connecthealth#DeactivateSubscription"
    " - status: 429 - id: com.amazonaws.connecthealth#TooManyRequestsException"
    " - reason: 429"
)


@pytest.fixture
def sleeps(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    """Records the pipeline's waits instead of waiting."""
    recorded: list[float] = []

    async def sleep(self: AsyncRequestPipeline[Any, Any], delay: float) -> None:
        recorded.append(delay)

    monkeypatch.setattr(AsyncRequestPipeline, "_sleep", sleep)
    return recorded


async def test_each_client_gets_its_own_throttle_strategy() -> None:
    """The client factory of the fixture gives each client a new throttle strategy."""
    async with (
        await create_connecthealth_client("us-east-1") as first,
        await create_connecthealth_client("us-east-1") as second,
    ):
        assert isinstance(first._config.retry_strategy, ThrottleRetryStrategy)
        assert first._config.retry_strategy is not second._config.retry_strategy


async def test_retries_a_throttle_three_times_and_returns(sleeps: list[float]) -> None:
    """Three throttles and then a success make 4 requests, one more than the default
    of 3 attempts allows.
    """
    async with await create_connecthealth_client("us-east-1") as client:
        controller = await mock_async(client)
        controller.expect_request().respond_with(
            429, THROTTLE_HEADERS, THROTTLE_BODY
        ).respond_with(429, THROTTLE_HEADERS, THROTTLE_BODY).respond_with(
            429, THROTTLE_HEADERS, THROTTLE_BODY
        ).respond_with(200, JSON_HEADERS, "{}")

        await client.deactivate_subscription(domain_id="d-1", subscription_id="s-1")

    assert len(controller.requests) == 4
    assert len(sleeps) == 3
    for n, wait in enumerate(sleeps):
        assert 0 <= wait <= 2**n


async def test_gives_up_after_30_attempts_with_a_note(sleeps: list[float]) -> None:
    """A throttle that never ends raises the original error after 30 attempts."""
    async with await create_connecthealth_client("us-east-1") as client:
        controller = await mock_async(client)
        controller.expect_request().respond_with(429, THROTTLE_HEADERS, THROTTLE_BODY)

        with pytest.raises(CallError) as caught:
            await client.deactivate_subscription(domain_id="d-1", subscription_id="s-1")

    assert "#TooManyRequestsException" in caught.value.message
    assert "gave up after 30 attempts" in "".join(caught.value.__notes__)
    assert len(controller.requests) == 30
    assert len(sleeps) == 29


async def test_does_not_retry_the_validation_error_of_create_domain(
    sleeps: list[float],
) -> None:
    """The unmodeled ValidationException of CreateDomain is raised after 1 request."""
    async with await create_connecthealth_client("us-east-1") as client:
        controller = await mock_async(client)
        controller.expect_request().respond_with(
            400, VALIDATION_HEADERS, json.dumps({"message": "x"})
        )

        with pytest.raises(CallError) as caught:
            await client.create_domain(name="d", tags={"Purpose": "IntegTest"})

    assert "#ValidationException" in caught.value.message
    assert len(controller.requests) == 1
    assert sleeps == []


def _fake_connecthealth_client(**calls: Any) -> MagicMock:
    client = MagicMock()
    client.__aenter__ = AsyncMock(return_value=client)
    client.__aexit__ = AsyncMock(return_value=False)
    client.create_domain = AsyncMock(return_value=MagicMock(domain_id="d-1"))
    client.create_subscription = AsyncMock(
        return_value=MagicMock(subscription_id="s-1")
    )
    client.deactivate_subscription = AsyncMock()
    inactive = MagicMock()
    inactive.subscription.status = SubscriptionStatus.INACTIVE
    client.get_subscription = AsyncMock(return_value=inactive)
    client.delete_domain = AsyncMock()
    for name, mock in calls.items():
        setattr(client, name, mock)
    return client


@pytest.mark.parametrize("failing_call", ["deactivate_subscription", "delete_domain"])
async def test_teardown_deletes_the_bucket_when_the_connecthealth_delete_fails(
    monkeypatch: pytest.MonkeyPatch, failing_call: str
) -> None:
    """When a call of the Connect Health delete raises at teardown, the fixture still
    deletes the bucket, and the error comes out of the fixture.
    """
    client = _fake_connecthealth_client(
        **{failing_call: AsyncMock(side_effect=CallError(WAVE_THROTTLE))}
    )
    s3 = MagicMock()
    s3.get_paginator.return_value.paginate.return_value = []

    async def fake_create_connecthealth_client(region: str) -> MagicMock:
        return client

    monkeypatch.setattr(
        conftest, "create_connecthealth_client", fake_create_connecthealth_client
    )

    def fake_create_s3_client(session: object) -> MagicMock:
        return s3

    monkeypatch.setattr(conftest, "create_s3_client", fake_create_s3_client)

    # The function under the pytest fixture, an async generator.
    fixture = cast(
        Callable[[], AsyncIterator[ConnectHealthResources]],
        getattr(conftest.connecthealth_resources, "__wrapped__"),
    )
    resources = fixture()
    domain_id, subscription_id, _ = await anext(resources)
    assert (domain_id, subscription_id) == ("d-1", "s-1")

    with pytest.raises(CallError) as caught:
        await anext(resources)

    assert caught.value.message == WAVE_THROTTLE
    s3.delete_bucket.assert_called_once()
    if failing_call == "deactivate_subscription":
        client.delete_domain.assert_not_called()
