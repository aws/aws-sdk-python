# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""The integration tests' retry strategy, against RDS wire responses."""

import logging
from typing import Any

import pytest
from aws_sdk_rds.aio.client import AsyncRDSClient
from aws_sdk_rds.aio.config import AsyncRDSConfig
from aws_sdk_rds.client import RDSClient
from aws_sdk_rds.config import RDSConfig
from aws_sdk_rds.models import (
    DBParameterGroupNotFoundFault,
    DeleteDBParameterGroupInput,
    DescribeDBParametersInput,
    ModifyDBParameterGroupInput,
)
from retries import ThrottleRetryStrategy, is_rds_throttle, rds_retry_strategy
from smithy_core.aio.client import AsyncRequestPipeline
from smithy_core.client import RequestPipeline
from smithy_core.exceptions import CallError, ClientTimeoutError
from smithy_test import mock
from smithy_test.aio import mock_async

from ..integration import create_async_client, create_sync_client

XML_HEADERS = {"content-type": "text/xml"}
NAMESPACE = "http://rds.amazonaws.com/doc/2014-10-31/"

# A throttle body from a CI run of these tests. The log cut it after "<Code>Thro" and
# picked up again at "Rate exceeded</Message>". The bytes in between are rebuilt from
# the code in the error message (Throttling) and the awsQuery error form.
THROTTLE = (
    f'<ErrorResponse xmlns="{NAMESPACE}">\n'
    "  <Error>\n"
    "    <Type>Sender</Type>\n"
    "    <Code>Throttling</Code>\n"
    "    <Message>Rate exceeded</Message>\n"
    "  </Error>\n"
    "  <RequestId>51677ac9-afbe-4cac-abe7-de87ebcf0816</RequestId>\n"
    "</ErrorResponse>\n"
)


def _ok(operation: str, result: str = "") -> str:
    return (
        f'<{operation}Response xmlns="{NAMESPACE}">{result}'
        "<ResponseMetadata><RequestId>req</RequestId></ResponseMetadata>"
        f"</{operation}Response>"
    )


MODIFY_OK = _ok(
    "ModifyDBParameterGroup",
    "<ModifyDBParameterGroupResult><DBParameterGroupName>pg</DBParameterGroupName>"
    "</ModifyDBParameterGroupResult>",
)
DESCRIBE_OK = _ok(
    "DescribeDBParameters",
    "<DescribeDBParametersResult><Parameters/></DescribeDBParametersResult>",
)
DELETE_OK = _ok("DeleteDBParameterGroup")


def _error(code: str) -> str:
    return (
        f'<ErrorResponse xmlns="{NAMESPACE}">'
        f"<Error><Type>Sender</Type><Code>{code}</Code><Message>x</Message></Error>"
        "<RequestId>req</RequestId></ErrorResponse>"
    )


def _modify() -> ModifyDBParameterGroupInput:
    return ModifyDBParameterGroupInput(db_parameter_group_name="pg", parameters=[])


def _delete() -> DeleteDBParameterGroupInput:
    return DeleteDBParameterGroupInput(db_parameter_group_name="pg")


@pytest.fixture
def sleeps(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    """Records the pipeline's waits instead of waiting, in both modes."""
    recorded: list[float] = []

    def sleep(self: RequestPipeline[Any, Any], delay: float) -> None:
        recorded.append(delay)

    async def sleep_async(self: AsyncRequestPipeline[Any, Any], delay: float) -> None:
        recorded.append(delay)

    monkeypatch.setattr(RequestPipeline, "_sleep", sleep)
    monkeypatch.setattr(AsyncRequestPipeline, "_sleep", sleep_async)
    return recorded


def _client() -> RDSClient:
    # The random value is fixed, so each wait is the top of its jitter range.
    strategy = rds_retry_strategy(random=lambda: 1.0)
    return RDSClient(RDSConfig.resolve(region="us-west-2", retry_strategy=strategy))


def test_retries_a_throttle_with_the_throttle_backoff(
    sleeps: list[float], caplog: pytest.LogCaptureFixture
) -> None:
    """Two Throttling 400s and then a success make 3 requests, waiting 1 s and 2 s."""
    client = _client()
    controller = mock(client)
    controller.expect_request().respond_with(400, XML_HEADERS, THROTTLE).respond_with(
        400, XML_HEADERS, THROTTLE
    ).respond_with(200, XML_HEADERS, MODIFY_OK)

    with caplog.at_level(logging.WARNING, logger="retries"):
        modified = client.modify_db_parameter_group(_modify())

    assert modified.db_parameter_group_name == "pg"
    assert len(controller.requests) == 3
    assert sleeps == [1.0, 2.0]
    assert len([r for r in caplog.records if r.name == "retries"]) == 2


async def test_retries_a_throttle_with_the_async_client(sleeps: list[float]) -> None:
    """The async client retries a Throttling 400 the same way."""
    strategy = rds_retry_strategy(random=lambda: 1.0)
    client = AsyncRDSClient(
        await AsyncRDSConfig.resolve(region="us-west-2", retry_strategy=strategy)
    )
    controller = await mock_async(client)
    controller.expect_request().respond_with(400, XML_HEADERS, THROTTLE).respond_with(
        400, XML_HEADERS, THROTTLE
    ).respond_with(200, XML_HEADERS, DESCRIBE_OK)

    await client.describe_db_parameters(
        DescribeDBParametersInput(db_parameter_group_name="pg")
    )

    assert len(controller.requests) == 3
    assert sleeps == [1.0, 2.0]


def test_gives_up_after_30_attempts_with_a_note(sleeps: list[float]) -> None:
    """A throttle that never ends raises the original error after 30 attempts."""
    client = _client()
    controller = mock(client)
    controller.expect_request().respond_with(400, XML_HEADERS, THROTTLE)

    with pytest.raises(CallError) as caught:
        client.modify_db_parameter_group(_modify())

    assert caught.value.message == (
        "Unknown error for operation com.amazonaws.rds#ModifyDBParameterGroup"
        " - status: 400, code: Throttling"
    )
    assert "gave up after 30 attempts" in "".join(caught.value.__notes__)
    assert len(controller.requests) == 30
    assert sleeps == [1.0, 2.0, 4.0, 8.0, 16.0, *[20.0] * 24]


def test_makes_one_request_and_no_wait_without_a_throttle(
    sleeps: list[float], caplog: pytest.LogCaptureFixture
) -> None:
    """A call that succeeds makes 1 request, waits for nothing and logs nothing."""
    client = _client()
    controller = mock(client)
    controller.expect_request().respond_with(200, XML_HEADERS, DELETE_OK)

    with caplog.at_level(logging.WARNING, logger="retries"):
        client.delete_db_parameter_group(_delete())

    assert len(controller.requests) == 1
    assert sleeps == []
    assert [r for r in caplog.records if r.name == "retries"] == []


def test_does_not_retry_an_unmodeled_error_with_another_code(
    sleeps: list[float],
) -> None:
    """An unmodeled 400 with another code is raised after 1 request."""
    client = _client()
    controller = mock(client)
    controller.expect_request().respond_with(
        400, XML_HEADERS, _error("InvalidParameterValue")
    )

    with pytest.raises(CallError, match="code: InvalidParameterValue$"):
        client.delete_db_parameter_group(_delete())

    assert len(controller.requests) == 1
    assert sleeps == []


def test_does_not_retry_a_modeled_error(sleeps: list[float]) -> None:
    """A modeled DBParameterGroupNotFound 404 is raised after 1 request."""
    client = _client()
    controller = mock(client)
    controller.expect_request().respond_with(
        404, XML_HEADERS, _error("DBParameterGroupNotFound")
    )

    with pytest.raises(DBParameterGroupNotFoundFault):
        client.delete_db_parameter_group(_delete())

    assert len(controller.requests) == 1
    assert sleeps == []


def test_keeps_3_attempts_for_other_retryable_errors(
    sleeps: list[float], caplog: pytest.LogCaptureFixture
) -> None:
    """A timeout, which the SDK retries, keeps the default of 3 attempts, unlogged."""
    client = _client()
    controller = mock(client)
    controller.expect_request().respond_with(408, XML_HEADERS, _error("RequestTimeout"))

    with caplog.at_level(logging.WARNING, logger="retries"):
        with pytest.raises(CallError):
            client.delete_db_parameter_group(_delete())

    assert len(controller.requests) == 3
    assert sleeps == [0.05, 0.1]
    assert [r for r in caplog.records if r.name == "retries"] == []


def _time_out_on(
    client: Any, monkeypatch: pytest.MonkeyPatch, timeouts: set[int]
) -> list[int]:
    """Makes each send whose number is in ``timeouts`` raise TimeoutError, which the
    pipeline raises as a ClientTimeoutError, and returns the numbers of the sends.
    """
    transport = client._config.transport
    send = transport.send
    sent: list[int] = []

    def send_or_time_out(*args: Any, **kwargs: Any) -> Any:
        sent.append(len(sent) + 1)
        if sent[-1] in timeouts:
            raise TimeoutError("connection timeout")
        return send(*args, **kwargs)

    monkeypatch.setattr(transport, "send", send_or_time_out)
    return sent


def test_retries_a_timeout_after_two_throttles(
    sleeps: list[float], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Two throttles and then a connection timeout: the timeout is retried, and its
    wait is the first wait of the 50 ms base.
    """
    client = _client()
    controller = mock(client)
    controller.expect_request().respond_with(400, XML_HEADERS, THROTTLE).respond_with(
        400, XML_HEADERS, THROTTLE
    ).respond_with(200, XML_HEADERS, MODIFY_OK)
    sent = _time_out_on(client, monkeypatch, {3})

    client.modify_db_parameter_group(_modify())

    assert sent == [1, 2, 3, 4]
    assert len(controller.requests) == 3
    assert sleeps == [1.0, 2.0, 0.05]


def test_gives_up_on_the_third_timeout_after_two_throttles(
    sleeps: list[float], monkeypatch: pytest.MonkeyPatch
) -> None:
    """After two throttles, three connection timeouts end the call: the timeouts
    keep their 3 attempts.
    """
    client = _client()
    controller = mock(client)
    controller.expect_request().respond_with(400, XML_HEADERS, THROTTLE).respond_with(
        400, XML_HEADERS, THROTTLE
    )
    sent = _time_out_on(client, monkeypatch, {3, 4, 5})

    with pytest.raises(ClientTimeoutError):
        client.modify_db_parameter_group(_modify())

    assert sent == [1, 2, 3, 4, 5]
    assert sleeps == [1.0, 2.0, 0.05, 0.1]


@pytest.mark.parametrize(
    "message",
    [
        "Unknown error for operation com.amazonaws.rds#ModifyDBParameterGroup - status: 400, code: ThrottlingException",
        "Unknown error for operation com.amazonaws.rds#ModifyDBParameterGroup - status: 400, code: InvalidParameterValue",
        "Unknown error for operation com.amazonaws.rds#ModifyDBParameterGroup - status: 500, code: Throttling",
        "Unknown error for operation com.amazonaws.iam#DeleteUser - status: 400, code: Throttling",
    ],
)
def test_rejects_other_messages(message: str) -> None:
    """The matcher takes the whole message, so another code, status or service is not
    an RDS throttle.
    """
    assert not is_rds_throttle(CallError(message))


def test_each_integration_client_gets_its_own_strategy(sleeps: list[float]) -> None:
    """The sync factory, which the [sync] tests use, gives each client its own
    strategy, and its client retries an RDS throttle on the teardown's delete.
    """
    with create_sync_client() as first, create_sync_client() as second:
        assert isinstance(first._config.retry_strategy, ThrottleRetryStrategy)
        assert first._config.retry_strategy is not second._config.retry_strategy

        controller = mock(first)
        controller.expect_request().respond_with(
            400, XML_HEADERS, THROTTLE
        ).respond_with(200, XML_HEADERS, DELETE_OK)
        first.delete_db_parameter_group(_delete())

    assert len(controller.requests) == 2
    assert len(sleeps) == 1


async def test_each_async_integration_client_gets_its_own_strategy(
    sleeps: list[float],
) -> None:
    """The async factory, which the [async] tests use, does the same."""
    async with (
        await create_async_client() as first,
        await create_async_client() as second,
    ):
        assert isinstance(first._config.retry_strategy, ThrottleRetryStrategy)
        assert first._config.retry_strategy is not second._config.retry_strategy

        controller = await mock_async(first)
        controller.expect_request().respond_with(
            400, XML_HEADERS, THROTTLE
        ).respond_with(200, XML_HEADERS, DELETE_OK)
        await first.delete_db_parameter_group(_delete())

    assert len(controller.requests) == 2
    assert len(sleeps) == 1


def test_jitters_the_throttle_wait(sleeps: list[float]) -> None:
    """With a random value of 0.5, the first throttle wait is 0.5 s."""
    strategy = rds_retry_strategy(random=lambda: 0.5)
    client = RDSClient(RDSConfig.resolve(region="us-west-2", retry_strategy=strategy))
    controller = mock(client)
    controller.expect_request().respond_with(400, XML_HEADERS, THROTTLE).respond_with(
        200, XML_HEADERS, MODIFY_OK
    )

    client.modify_db_parameter_group(_modify())

    assert sleeps == [0.5]


def test_rejects_a_subclass_of_call_error() -> None:
    """Only a plain CallError is an RDS throttle."""

    class _Subclass(CallError):
        pass

    message = (
        "Unknown error for operation com.amazonaws.rds#ModifyDBParameterGroup"
        " - status: 400, code: Throttling"
    )
    assert not is_rds_throttle(_Subclass(message))
