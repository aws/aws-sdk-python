# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""The integration tests' retry strategy, against IAM wire responses."""

import logging
from typing import Any

import pytest
from aws_sdk_iam.aio.client import AsyncIAMClient
from aws_sdk_iam.aio.config import AsyncIAMConfig
from aws_sdk_iam.client import IAMClient
from aws_sdk_iam.config import IAMConfig
from aws_sdk_iam.models import DeleteUserInput, NoSuchEntityException
from retries import ThrottleRetryStrategy, iam_retry_strategy, is_iam_throttle
from smithy_core.aio.client import AsyncRequestPipeline
from smithy_core.client import RequestPipeline
from smithy_core.exceptions import CallError, ClientTimeoutError
from smithy_test import mock
from smithy_test.aio import mock_async

from ..integration import create_async_client, create_sync_client

XML_HEADERS = {"content-type": "text/xml"}
OK = (
    '<DeleteUserResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">'
    "<ResponseMetadata><RequestId>req</RequestId></ResponseMetadata>"
    "</DeleteUserResponse>"
)


def _error(code: str) -> str:
    return (
        '<ErrorResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">'
        f"<Error><Type>Sender</Type><Code>{code}</Code><Message>x</Message></Error>"
        "<RequestId>req</RequestId></ErrorResponse>"
    )


THROTTLE = _error("Throttling")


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


def _client() -> IAMClient:
    # The random value is fixed, so each wait is the top of its jitter range.
    strategy = iam_retry_strategy(random=lambda: 1.0)
    return IAMClient(IAMConfig.resolve(region="us-east-1", retry_strategy=strategy))


def test_retries_a_throttle_with_the_throttle_backoff(
    sleeps: list[float], caplog: pytest.LogCaptureFixture
) -> None:
    """Two Throttling 400s and then a success make 3 requests, waiting 1 s and 2 s."""
    client = _client()
    controller = mock(client)
    controller.expect_request().respond_with(400, XML_HEADERS, THROTTLE).respond_with(
        400, XML_HEADERS, THROTTLE
    ).respond_with(200, XML_HEADERS, OK)

    with caplog.at_level(logging.WARNING, logger="retries"):
        client.delete_user(DeleteUserInput(user_name="u"))

    assert len(controller.requests) == 3
    assert sleeps == [1.0, 2.0]
    assert len([r for r in caplog.records if r.name == "retries"]) == 2


async def test_retries_a_throttle_with_the_async_client(sleeps: list[float]) -> None:
    """The async client retries a Throttling 400 the same way."""
    strategy = iam_retry_strategy(random=lambda: 1.0)
    client = AsyncIAMClient(
        await AsyncIAMConfig.resolve(region="us-east-1", retry_strategy=strategy)
    )
    controller = await mock_async(client)
    controller.expect_request().respond_with(400, XML_HEADERS, THROTTLE).respond_with(
        400, XML_HEADERS, THROTTLE
    ).respond_with(200, XML_HEADERS, OK)

    await client.delete_user(DeleteUserInput(user_name="u"))

    assert len(controller.requests) == 3
    assert sleeps == [1.0, 2.0]


def test_gives_up_after_10_attempts_with_a_note(sleeps: list[float]) -> None:
    """A throttle that never ends raises the original error after 10 attempts."""
    client = _client()
    controller = mock(client)
    controller.expect_request().respond_with(400, XML_HEADERS, THROTTLE)

    with pytest.raises(CallError) as caught:
        client.delete_user(DeleteUserInput(user_name="u"))

    assert caught.value.message.endswith("#DeleteUser - status: 400, code: Throttling")
    assert "gave up after 10 attempts" in "".join(caught.value.__notes__)
    assert len(controller.requests) == 10
    assert sleeps == [1.0, 2.0, 4.0, 8.0, 16.0, 20.0, 20.0, 20.0, 20.0]


def test_makes_one_request_and_no_wait_without_a_throttle(
    sleeps: list[float], caplog: pytest.LogCaptureFixture
) -> None:
    """A call that succeeds makes 1 request, waits for nothing and logs nothing."""
    client = _client()
    controller = mock(client)
    controller.expect_request().respond_with(200, XML_HEADERS, OK)

    with caplog.at_level(logging.WARNING, logger="retries"):
        client.delete_user(DeleteUserInput(user_name="u"))

    assert len(controller.requests) == 1
    assert sleeps == []
    assert [r for r in caplog.records if r.name == "retries"] == []


def test_does_not_retry_an_unmodeled_validation_error(sleeps: list[float]) -> None:
    """An unmodeled 400 with another code is raised after 1 request."""
    client = _client()
    controller = mock(client)
    controller.expect_request().respond_with(
        400, XML_HEADERS, _error("ValidationError")
    )

    with pytest.raises(CallError, match="code: ValidationError$"):
        client.delete_user(DeleteUserInput(user_name="u"))

    assert len(controller.requests) == 1
    assert sleeps == []


def test_does_not_retry_a_modeled_error(sleeps: list[float]) -> None:
    """A modeled NoSuchEntity 404 is raised after 1 request."""
    client = _client()
    controller = mock(client)
    controller.expect_request().respond_with(404, XML_HEADERS, _error("NoSuchEntity"))

    with pytest.raises(NoSuchEntityException):
        client.delete_user(DeleteUserInput(user_name="u"))

    assert len(controller.requests) == 1


def test_keeps_3_attempts_for_other_retryable_errors(
    sleeps: list[float], caplog: pytest.LogCaptureFixture
) -> None:
    """A timeout, which the SDK retries, keeps the default of 3 attempts, unlogged."""
    client = _client()
    controller = mock(client)
    controller.expect_request().respond_with(408, XML_HEADERS, _error("RequestTimeout"))

    with caplog.at_level(logging.WARNING, logger="retries"):
        with pytest.raises(CallError):
            client.delete_user(DeleteUserInput(user_name="u"))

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
    ).respond_with(200, XML_HEADERS, OK)
    sent = _time_out_on(client, monkeypatch, {3})

    client.delete_user(DeleteUserInput(user_name="u"))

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
        client.delete_user(DeleteUserInput(user_name="u"))

    assert sent == [1, 2, 3, 4, 5]
    assert sleeps == [1.0, 2.0, 0.05, 0.1]


def test_a_throttle_keeps_the_count_of_timeouts_before_it(
    sleeps: list[float], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Two connection timeouts, a throttle, and then a third timeout: the third
    timeout ends the call at attempt 4, because the throttle does not set the count
    of timeouts back to 0.
    """
    client = _client()
    controller = mock(client)
    controller.expect_request().respond_with(400, XML_HEADERS, THROTTLE).respond_with(
        200, XML_HEADERS, OK
    )
    sent = _time_out_on(client, monkeypatch, {1, 2, 4, 5})

    with pytest.raises(ClientTimeoutError):
        client.delete_user(DeleteUserInput(user_name="u"))

    assert sent == [1, 2, 3, 4]
    assert len(controller.requests) == 1
    assert sleeps == [0.05, 0.1, 4.0]


def test_a_timeout_on_attempt_10_after_9_throttles_ends_the_call(
    sleeps: list[float], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Nine throttles and then a connection timeout on attempt 10: the call ends with
    no attempt 11, because a call makes at most 10 attempts in all.
    """
    client = _client()
    controller = mock(client)
    expectation = controller.expect_request()
    for _ in range(9):
        expectation = expectation.respond_with(400, XML_HEADERS, THROTTLE)
    expectation.respond_with(200, XML_HEADERS, OK)
    sent = _time_out_on(client, monkeypatch, {10})

    with pytest.raises(ClientTimeoutError):
        client.delete_user(DeleteUserInput(user_name="u"))

    assert sent == list(range(1, 11))
    assert len(controller.requests) == 9
    assert sleeps == [1.0, 2.0, 4.0, 8.0, 16.0, 20.0, 20.0, 20.0, 20.0]


def test_keeps_retrying_throttles_over_many_calls() -> None:
    """The retry quota does not run out before the attempt cap on a throttled client."""
    strategy = iam_retry_strategy(random=lambda: 0.0)
    throttle = CallError(
        "Unknown error for operation com.amazonaws.iam#DeleteUser"
        " - status: 400, code: Throttling"
    )

    # With the default quota of 500 tokens, call 13 would stop after 5 attempts.
    for _ in range(50):
        token = strategy.acquire_initial_retry_token()
        for _ in range(9):
            token = strategy.refresh_retry_token_for_retry(
                token_to_renew=token, error=throttle
            )
        strategy.record_success(token=token)


@pytest.mark.parametrize(
    "message",
    [
        "Unknown error for operation com.amazonaws.iam#DeleteUser - status: 400, code: ThrottlingException",
        "Unknown error for operation com.amazonaws.iam#DeleteUser - status: 400, code: ValidationError",
        "Unknown error for operation com.amazonaws.iam#DeleteUser - status: 500, code: Throttling",
        "Unknown error for operation com.amazonaws.iam#DeleteUser - status: 400, code: throttling",
    ],
)
def test_rejects_other_messages(message: str) -> None:
    """The matcher takes the whole message, so another code or status is not a throttle."""
    assert not is_iam_throttle(CallError(message))


def test_each_integration_client_gets_its_own_strategy() -> None:
    """The integration tests' clients use the strategy, one instance per client."""
    first = create_sync_client()._config.retry_strategy
    second = create_sync_client()._config.retry_strategy

    assert isinstance(first, ThrottleRetryStrategy)
    assert isinstance(second, ThrottleRetryStrategy)
    assert first is not second


async def test_each_async_integration_client_gets_its_own_strategy() -> None:
    """The async factory, which the [async] tests use, also gives each client its own."""
    async with (
        await create_async_client() as first,
        await create_async_client() as second,
    ):
        assert isinstance(first._config.retry_strategy, ThrottleRetryStrategy)
        assert isinstance(second._config.retry_strategy, ThrottleRetryStrategy)
        assert first._config.retry_strategy is not second._config.retry_strategy
