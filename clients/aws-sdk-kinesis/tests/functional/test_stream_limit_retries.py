# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""The integration tests' wait on the account's limit of streams in CREATING or
DELETING, against Kinesis wire responses and a fake clock.
"""

import json
import logging
from collections.abc import Iterator
from typing import Any

import pytest
from aws_sdk_kinesis.client import KinesisClient
from aws_sdk_kinesis.models import LimitExceededException, ResourceInUseException
from smithy_core.client import RequestPipeline
from smithy_test import HTTPMockController, mock

from ..integration import (
    STREAM_LIMIT_DEADLINE_SECONDS,
    _stream,
    create_sync_client,
    is_stream_limit,
)

NAME = "aws-sdk-python-integ-0123456789abcdef"
JSON = {"content-type": "application/x-amz-json-1.1", "x-amzn-requestid": "req"}


def _target(operation: str) -> dict[str, str]:
    return {"x-amz-target": f"Kinesis_20131202.{operation}"}


def _error(error_type: str, message: str) -> str:
    return json.dumps({"__type": error_type, "message": message})


# The body CreateStream sends when five streams of the account are in CREATING or
# DELETING, with its two spaces after "number".
IN_FLIGHT_LIMIT = _error(
    "LimitExceededException",
    "This request would have exceed the limit on the number  of streams that can"
    " simultaneously be in CREATING or DELETING for the account 123456789012."
    " Limit: 5.",
)
# The per-account call rate. Not captured from the service: the wording is assumed, and
# the matcher accepts any LimitExceededException message that starts with
# "Rate exceeded for ".
RATE_LIMIT = _error("LimitExceededException", "Rate exceeded for account 123456789012.")
# Caps that no wait clears. Not captured from the service: the wording is written from
# the Kinesis quotas page, and the matcher rejects any message without the in-flight
# or rate text.
SHARD_CAP = _error(
    "LimitExceededException",
    "This request would exceed the shard limit for the account 123456789012 in"
    " us-west-2. Current shard count for the account: 20000. Limit: 20000.",
)
ON_DEMAND_CAP = _error(
    "LimitExceededException",
    "This request would exceed the limit of 50 on-demand streams for the account"
    " 123456789012.",
)
IN_USE = _error("ResourceInUseException", f"Stream {NAME} under account x is in use.")
NOT_FOUND = _error("ResourceNotFoundException", f"Stream {NAME} not found.")

ACTIVE = json.dumps(
    {
        "StreamDescriptionSummary": {
            "StreamName": NAME,
            "StreamARN": f"arn:aws:kinesis:us-west-2:123456789012:stream/{NAME}",
            "StreamStatus": "ACTIVE",
            "StreamModeDetails": {"StreamMode": "ON_DEMAND"},
            "RetentionPeriodHours": 24,
            "StreamCreationTimestamp": 1764950400,
            "EnhancedMonitoring": [{"ShardLevelMetrics": []}],
            "OpenShardCount": 2,
        }
    }
)


def _shard(shard_id: str) -> dict[str, Any]:
    return {
        "ShardId": shard_id,
        "HashKeyRange": {"StartingHashKey": "0", "EndingHashKey": "1"},
        "SequenceNumberRange": {"StartingSequenceNumber": "1"},
    }


SHARDS = json.dumps(
    {"Shards": [_shard("shardId-000000000000"), _shard("shardId-000000000001")]}
)


class FakeClock:
    """A clock that moves only when ``sleep`` is called."""

    def __init__(self) -> None:
        self.now = 0.0
        self.sleeps: list[float] = []

    def __call__(self) -> float:
        return self.now

    def sleep(self, delay: float) -> None:
        self.sleeps.append(delay)
        self.now += delay


@pytest.fixture
def pipeline_sleeps(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    """Records the client's own retry waits instead of waiting."""
    recorded: list[float] = []

    def sleep(self: RequestPipeline[Any, Any], delay: float) -> None:
        recorded.append(delay)

    monkeypatch.setattr(RequestPipeline, "_sleep", sleep)
    return recorded


@pytest.fixture
def client() -> Iterator[KinesisClient]:
    with create_sync_client() as client:
        yield client


def _expect_create(controller: HTTPMockController, *bodies: str) -> None:
    """Expect one CreateStream for each error body, and a last one that succeeds."""
    expectation = controller.expect_request(headers=_target("CreateStream")).times(
        len(bodies) + 1
    )
    for body in bodies:
        expectation.respond_with(400, JSON, body)
    expectation.respond_with(200, JSON, "{}")


def _expect_active(controller: HTTPMockController) -> None:
    controller.expect_request(headers=_target("DescribeStreamSummary")).respond_with(
        200, JSON, ACTIVE
    )
    controller.expect_request(headers=_target("ListShards")).respond_with(
        200, JSON, SHARDS
    )


def _expect_delete(controller: HTTPMockController, *bodies: str) -> None:
    """Expect one DeleteStream for each error body, a last one that succeeds, and
    the read that finds the stream gone.
    """
    expectation = controller.expect_request(
        headers=_target("DeleteStream"),
        body=lambda b: json.loads(b)["StreamName"] == NAME,
    ).times(len(bodies) + 1)
    for body in bodies:
        expectation.respond_with(400, JSON, body)
    expectation.respond_with(200, JSON, "{}")
    controller.expect_request(headers=_target("DescribeStreamSummary")).respond_with(
        400, JSON, NOT_FOUND
    )


def _operations(controller: HTTPMockController) -> list[str]:
    return [
        str(r.fields["x-amz-target"].as_string()).removeprefix("Kinesis_20131202.")
        for r in controller.requests
    ]


def test_create_waits_out_the_limit_of_streams_in_flight(
    client: KinesisClient,
    pipeline_sleeps: list[float],
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Two in-flight limit errors at CreateStream are waited out, then the stream is
    used and deleted.
    """
    clock = FakeClock()
    with mock(client) as controller:
        _expect_create(controller, IN_FLIGHT_LIMIT, IN_FLIGHT_LIMIT)
        _expect_active(controller)
        _expect_delete(controller)

        with caplog.at_level(logging.WARNING, logger="retries"):
            with _stream(
                client, NAME, sleep=clock.sleep, clock=clock, rand=lambda: 1.0
            ) as name:
                assert name == NAME
                assert _operations(controller)[-1] == "ListShards"

    assert _operations(controller) == [
        "CreateStream",
        "CreateStream",
        "CreateStream",
        "DescribeStreamSummary",
        "ListShards",
        "DeleteStream",
        "DescribeStreamSummary",
    ]
    assert clock.sleeps == [15.0, 30.0]
    assert pipeline_sleeps == []
    assert len([r for r in caplog.records if r.name == "retries"]) == 2


def test_create_waits_out_the_call_rate(
    client: KinesisClient, pipeline_sleeps: list[float]
) -> None:
    """A rate limit error at CreateStream is waited out too."""
    clock = FakeClock()
    with mock(client) as controller:
        _expect_create(controller, RATE_LIMIT)
        _expect_active(controller)
        _expect_delete(controller)

        with _stream(client, NAME, sleep=clock.sleep, clock=clock, rand=lambda: 0.5):
            pass

    assert _operations(controller).count("CreateStream") == 2
    assert clock.sleeps == [7.5]


@pytest.mark.parametrize("body", [SHARD_CAP, ON_DEMAND_CAP, IN_USE])
def test_create_raises_another_error_at_once(
    client: KinesisClient, pipeline_sleeps: list[float], body: str
) -> None:
    """A cap that no wait clears, or another error, is raised after 1 request, and
    nothing is deleted.
    """
    clock = FakeClock()
    with mock(client) as controller:
        controller.expect_request(headers=_target("CreateStream")).respond_with(
            400, JSON, body
        )

        with pytest.raises((LimitExceededException, ResourceInUseException)):
            with _stream(client, NAME, sleep=clock.sleep, clock=clock):
                pytest.fail("the stream was yielded")

    assert _operations(controller) == ["CreateStream"]
    assert clock.sleeps == []
    assert pipeline_sleeps == []


def test_create_raises_the_limit_error_at_the_deadline(
    client: KinesisClient, pipeline_sleeps: list[float]
) -> None:
    """A limit that never frees ends at the deadline with the service's error."""
    clock = FakeClock()
    with mock(client) as controller:
        controller.expect_request(headers=_target("CreateStream")).respond_with(
            400, JSON, IN_FLIGHT_LIMIT
        )

        with pytest.raises(LimitExceededException) as caught:
            with _stream(
                client, NAME, sleep=clock.sleep, clock=clock, rand=lambda: 1.0
            ):
                pytest.fail("the stream was yielded")

    # 15 + 30 + 9 * 60 = 585, so the last wait is clamped to the 15 s left.
    assert STREAM_LIMIT_DEADLINE_SECONDS == 600
    assert clock.sleeps == [15.0, 30.0, *[60.0] * 9, 15.0]
    assert clock.now == 600
    assert set(_operations(controller)) == {"CreateStream"}
    assert len(controller.requests) == 13
    assert "CREATING or DELETING" in caught.value.message
    assert "13 attempts" in "".join(caught.value.__notes__)
    assert pipeline_sleeps == []


def test_delete_waits_out_the_limit_of_streams_in_flight(
    client: KinesisClient, pipeline_sleeps: list[float]
) -> None:
    """The limit at DeleteStream is waited out, and the delete is then waited for."""
    clock = FakeClock()
    with mock(client) as controller:
        _expect_create(controller)
        _expect_active(controller)
        _expect_delete(controller, IN_FLIGHT_LIMIT, RATE_LIMIT)

        with _stream(client, NAME, sleep=clock.sleep, clock=clock, rand=lambda: 1.0):
            pass

    assert _operations(controller)[-4:] == [
        "DeleteStream",
        "DeleteStream",
        "DeleteStream",
        "DescribeStreamSummary",
    ]
    assert clock.sleeps == [15.0, 30.0]


def test_delete_runs_when_the_test_fails(
    client: KinesisClient, pipeline_sleeps: list[float]
) -> None:
    """A failing test still deletes its stream, and its error is the one raised."""
    clock = FakeClock()
    with mock(client) as controller:
        _expect_create(controller)
        _expect_active(controller)
        _expect_delete(controller, IN_FLIGHT_LIMIT)

        with pytest.raises(ValueError, match="test body"):
            with _stream(
                client, NAME, sleep=clock.sleep, clock=clock, rand=lambda: 1.0
            ):
                raise ValueError("test body")

    assert _operations(controller).count("DeleteStream") == 2
    assert clock.sleeps == [15.0]


def test_failed_delete_raises_and_names_the_stream(
    client: KinesisClient, pipeline_sleeps: list[float]
) -> None:
    """A delete that never gets past the limit raises its error with the stream name."""
    clock = FakeClock()
    with mock(client) as controller:
        _expect_create(controller)
        _expect_active(controller)
        controller.expect_request(headers=_target("DeleteStream")).respond_with(
            400, JSON, IN_FLIGHT_LIMIT
        )

        with pytest.raises(LimitExceededException) as caught:
            with _stream(
                client, NAME, sleep=clock.sleep, clock=clock, rand=lambda: 1.0
            ):
                pass

    notes = "".join(caught.value.__notes__)
    assert f"stream {NAME} was not deleted" in notes
    assert clock.now == 600
    # No wait for a delete that did not start.
    assert _operations(controller)[-1] == "DeleteStream"


def test_failed_delete_with_another_error_raises_at_once(
    client: KinesisClient, pipeline_sleeps: list[float]
) -> None:
    """A delete that fails on another error raises it at once with the stream name."""
    clock = FakeClock()
    with mock(client) as controller:
        _expect_create(controller)
        _expect_active(controller)
        controller.expect_request(headers=_target("DeleteStream")).respond_with(
            400, JSON, IN_USE
        )

        with pytest.raises(ResourceInUseException) as caught:
            with _stream(client, NAME, sleep=clock.sleep, clock=clock):
                pass

    assert f"stream {NAME} was not deleted" in "".join(caught.value.__notes__)
    assert _operations(controller).count("DeleteStream") == 1
    assert clock.sleeps == []


@pytest.mark.parametrize(
    ("body", "expected"),
    [
        (IN_FLIGHT_LIMIT, True),
        (RATE_LIMIT, True),
        (SHARD_CAP, False),
        (ON_DEMAND_CAP, False),
        # Names the state but not the limit of streams in flight.
        (_error("LimitExceededException", "Stream x is in CREATING state."), False),
    ],
)
def test_is_stream_limit(
    client: KinesisClient, pipeline_sleeps: list[float], body: str, expected: bool
) -> None:
    """Only the limits that a wait clears match, read from the deserialized error."""
    clock = FakeClock()
    with mock(client) as controller:
        controller.expect_request().respond_with(400, JSON, body)
        with pytest.raises(LimitExceededException) as caught:
            with _stream(client, NAME, sleep=clock.sleep, clock=clock, deadline=0):
                pass

    assert is_stream_limit(caught.value) is expected


def test_is_stream_limit_rejects_another_error_type(
    client: KinesisClient, pipeline_sleeps: list[float]
) -> None:
    """The in-flight message on an error of another type does not match."""
    message = json.loads(IN_FLIGHT_LIMIT)["message"]
    clock = FakeClock()
    with mock(client) as controller:
        controller.expect_request().respond_with(
            400, JSON, _error("ResourceInUseException", message)
        )
        with pytest.raises(ResourceInUseException) as caught:
            with _stream(client, NAME, sleep=clock.sleep, clock=clock):
                pass

    assert is_stream_limit(caught.value) is False


def test_delete_runs_when_the_wait_for_active_fails(
    client: KinesisClient, pipeline_sleeps: list[float]
) -> None:
    """A stream whose wait for ACTIVE fails is still deleted."""
    clock = FakeClock()
    with mock(client) as controller:
        _expect_create(controller)
        controller.expect_request(
            headers=_target("DescribeStreamSummary")
        ).respond_with(400, JSON, RATE_LIMIT)
        _expect_delete(controller)

        with pytest.raises(LimitExceededException):
            with _stream(client, NAME, sleep=clock.sleep, clock=clock):
                pytest.fail("the stream was yielded")

    assert _operations(controller).count("DeleteStream") == 1


@pytest.mark.parametrize(
    "message",
    [
        "This request would exceed the shard limit. Rate exceeded for account x.",
        "Rate exceeded",
    ],
)
def test_is_stream_limit_rate_needs_the_start_of_the_message(message: str) -> None:
    """The rate text counts only at the start of the message."""
    assert is_stream_limit(LimitExceededException(message=message)) is False
