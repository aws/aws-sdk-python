# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""The integration tests' wait on the Lex locale build quota, with stubbed boto3 clients."""

import logging
import random
import time
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING, Any

import boto3
import pytest
from botocore.stub import ANY, Stubber
from retries import retry_on_quota

from ..integration import _lex_bot

if TYPE_CHECKING:
    from types_boto3_iam import IAMClient
    from types_boto3_lexv2_models import LexModelsV2Client
    from types_boto3_sts import STSClient

BOT_ID = "BOTID12345"
QUOTA_MESSAGE = (
    "Validation failed for quota bot-locale-builds-per-account. The maximum is 5,"
    " but account 123456789012 requested 6."
)


class Quota(Exception):
    pass


class FakeClock:
    """A clock that moves only when ``sleep`` is called."""

    def __init__(self) -> None:
        self.now = 0.0
        self.sleeps: list[float] = []

    def __call__(self) -> float:
        return self.now

    def sleep(self, delay: float) -> None:
        assert len(self.sleeps) < 50, "more waits than any test expects"
        self.sleeps.append(delay)
        self.now += delay


class Outcomes:
    """A call that raises or returns each outcome in turn, then repeats the last one."""

    def __init__(self, *outcomes: Exception | str) -> None:
        self._outcomes = outcomes
        self.count = 0

    def __call__(self) -> str:
        outcome = self._outcomes[min(self.count, len(self._outcomes) - 1)]
        self.count += 1
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


def _is_quota(error: Exception) -> bool:
    return isinstance(error, Quota)


def _wait(call: Outcomes, clock: FakeClock, rand: float = 1.0, **kwargs: float) -> str:
    return retry_on_quota(
        call, _is_quota, sleep=clock.sleep, clock=clock, rand=lambda: rand, **kwargs
    )


def test_retries_the_quota_with_jittered_doubling_waits(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Two quota errors, then a success: 3 calls, waits of 0.5 * 15 s and 0.25 * 30 s, and
    one warning for each wait."""
    clock = FakeClock()
    call = Outcomes(Quota("busy"), Quota("busy"), "built")

    with caplog.at_level(logging.DEBUG, logger="retries"):
        assert (
            retry_on_quota(
                call,
                _is_quota,
                sleep=clock.sleep,
                clock=clock,
                rand=iter([0.5, 0.25]).__next__,
            )
            == "built"
        )

    assert call.count == 3
    assert clock.sleeps == [7.5, 7.5]
    records = [r for r in caplog.records if r.name == "retries"]
    assert [(r.levelname, r.getMessage()) for r in records] == [
        ("WARNING", "Quota reached at attempt 1, retrying in 7.5 s: busy"),
        ("WARNING", "Quota reached at attempt 2, retrying in 7.5 s: busy"),
    ]


def test_clamps_the_last_wait_and_raises_at_the_deadline() -> None:
    """A quota that never frees ends at the deadline exactly, with a note."""
    clock = FakeClock()
    call = Outcomes(Quota())

    with pytest.raises(Quota) as caught:
        _wait(call, clock)

    # 15 + 30 + 14 * 60 = 885, so the last wait is clamped to the 15 s left.
    assert clock.sleeps == [15.0, 30.0, *[60.0] * 14, 15.0]
    assert clock.now == 900
    assert call.count == 18
    assert caught.value.__notes__ == [
        "tests/retries.py waited 900 s over 18 attempts"
        " for the quota, up to its deadline of 900 s"
    ]


def test_counts_the_deadline_from_the_clock_at_the_start() -> None:
    """A clock that starts at 1000 s still waits 900 s, to 1900 s, over 18 attempts."""
    clock = FakeClock()
    clock.now = 1000.0
    call = Outcomes(Quota())

    with pytest.raises(Quota) as caught:
        _wait(call, clock)

    assert clock.sleeps == [15.0, 30.0, *[60.0] * 14, 15.0]
    assert clock.now == 1900
    assert call.count == 18
    assert "18 attempts" in "".join(caught.value.__notes__)


def test_raises_at_once_when_no_time_is_left() -> None:
    """With a deadline of 0 s, the quota error is raised after 1 call and no wait."""
    clock = FakeClock()
    call = Outcomes(Quota())

    with pytest.raises(Quota) as caught:
        _wait(call, clock, deadline=0)

    assert call.count == 1
    assert clock.sleeps == []
    assert caught.value.__notes__ == [
        "tests/retries.py waited 0 s over 1 attempts"
        " for the quota, up to its deadline of 0 s"
    ]


def test_caps_a_base_above_the_cap() -> None:
    """A base of 5 s with a cap of 4 s waits 4 s, then the 2 s left of a 10 s deadline."""
    clock = FakeClock()
    call = Outcomes(Quota())

    with pytest.raises(Quota):
        _wait(call, clock, base=5.0, cap=4.0, deadline=10)

    assert clock.sleeps == [4.0, 4.0, 2.0]
    assert call.count == 4


@dataclass
class Stubbed:
    """Stubbed boto3 clients for the bot fixture, and their stubbers."""

    iam: Any
    lex: Any
    sts: Any
    iam_stub: Stubber
    lex_stub: Stubber

    def build_error(self, code: str, message: str, status: int) -> None:
        self.lex_stub.add_client_error(
            "build_bot_locale",
            service_error_code=code,
            service_message=message,
            http_status_code=status,
        )

    def expect_teardown(self) -> None:
        self.lex_stub.add_response(
            "delete_bot",
            {"botId": BOT_ID, "botStatus": "Deleting"},
            {"botId": BOT_ID, "skipResourceInUseCheck": True},
        )
        self.iam_stub.add_response("delete_role", {}, {"RoleName": ANY})

    def bot(self, clock: FakeClock) -> Any:
        return _lex_bot(
            self.iam,
            self.lex,
            self.sts,
            "suffix",
            sleep=clock.sleep,
            clock=clock,
            rand=lambda: 1.0,
        )


@contextmanager
def _clients(monkeypatch: pytest.MonkeyPatch) -> Iterator[Stubbed]:
    """Clients that answer from stubs and never reach a network, with the role created."""
    monkeypatch.setenv("AWS_CONFIG_FILE", "/nonexistent")
    monkeypatch.setenv("AWS_SHARED_CREDENTIALS_FILE", "/nonexistent")
    monkeypatch.delenv("AWS_PROFILE", raising=False)
    session = boto3.Session(
        aws_access_key_id="x", aws_secret_access_key="x", region_name="us-east-1"
    )
    iam: IAMClient = session.client("iam")
    lex: LexModelsV2Client = session.client("lexv2-models")
    sts: STSClient = session.client("sts")
    with Stubber(iam) as iam_stub, Stubber(lex) as lex_stub, Stubber(sts) as sts_stub:
        sts_stub.add_response(
            "get_caller_identity",
            {
                "Account": "123456789012",
                "UserId": "AIDAEXAMPLE",
                "Arn": "arn:aws:iam::123456789012:user/x",
            },
        )
        iam_stub.add_response(
            "create_role",
            {
                "Role": {
                    "Path": "/",
                    "RoleName": "role",
                    "RoleId": "AROAEXAMPLEEXAMPLE1",
                    "Arn": "arn:aws:iam::123456789012:role/role",
                    "CreateDate": datetime(2026, 12, 4),
                }
            },
        )
        yield Stubbed(iam, lex, sts, iam_stub, lex_stub)
        iam_stub.assert_no_pending_responses()
        lex_stub.assert_no_pending_responses()
        sts_stub.assert_no_pending_responses()


@pytest.fixture
def stubbed(monkeypatch: pytest.MonkeyPatch) -> Iterator[Stubbed]:
    """The stubbed clients, set up to create a bot up to its build."""
    with _clients(monkeypatch) as s:
        s.lex_stub.add_response("create_bot", {"botId": BOT_ID})
        s.lex_stub.add_response("describe_bot", {"botStatus": "Available"})
        s.lex_stub.add_response("create_bot_locale", {})
        s.lex_stub.add_response("describe_bot_locale", {"botLocaleStatus": "NotBuilt"})
        s.lex_stub.add_response("create_intent", {})
        yield s


def test_bot_build_waits_out_the_quota(stubbed: Stubbed) -> None:
    """Two 402 quota errors at BuildBotLocale are waited out, and the bot is deleted after."""
    stubbed.build_error("ServiceQuotaExceededException", QUOTA_MESSAGE, 402)
    stubbed.build_error("ServiceQuotaExceededException", QUOTA_MESSAGE, 402)
    stubbed.lex_stub.add_response("build_bot_locale", {})
    stubbed.lex_stub.add_response("describe_bot_locale", {"botLocaleStatus": "Built"})
    stubbed.expect_teardown()
    clock = FakeClock()

    with stubbed.bot(clock) as bot_id:
        assert bot_id == BOT_ID

    assert clock.sleeps == [15.0, 30.0]
    # The fixture calls _lex_bot with no sleep, clock or rand.
    assert getattr(_lex_bot, "__wrapped__").__kwdefaults__ == {
        "sleep": time.sleep,
        "clock": time.monotonic,
        "rand": random.random,
    }


def test_failed_build_still_deletes_the_bot(stubbed: Stubbed) -> None:
    """A build that fails on another error raises it at once and still deletes the bot."""
    stubbed.build_error("ValidationException", "bad locale", 400)
    stubbed.expect_teardown()
    clock = FakeClock()

    with pytest.raises(stubbed.lex.exceptions.ValidationException):
        with stubbed.bot(clock):
            pass

    stubbed.lex_stub.assert_no_pending_responses()
    stubbed.iam_stub.assert_no_pending_responses()
    assert clock.sleeps == []


@pytest.mark.parametrize(
    "message",
    [
        "Validation failed for quota bot-locale-builds-per-bot. The maximum is 5.",
        "Validation failed for quota BOT-LOCALE-BUILDS-PER-ACCOUNT. The maximum is 5.",
    ],
)
def test_another_quota_is_raised_at_once(stubbed: Stubbed, message: str) -> None:
    """A ServiceQuotaExceededException for another quota is not waited out."""
    stubbed.build_error("ServiceQuotaExceededException", message, 402)
    stubbed.expect_teardown()
    clock = FakeClock()

    with pytest.raises(stubbed.lex.exceptions.ServiceQuotaExceededException):
        with stubbed.bot(clock):
            pass

    assert clock.sleeps == []


def test_another_error_that_names_the_build_quota_is_raised_at_once(
    stubbed: Stubbed,
) -> None:
    """An error of another type is not waited out, even when it names the build quota."""
    stubbed.build_error("ValidationException", QUOTA_MESSAGE, 400)
    stubbed.expect_teardown()
    clock = FakeClock()

    with pytest.raises(stubbed.lex.exceptions.ValidationException):
        with stubbed.bot(clock):
            pass

    assert clock.sleeps == []


def test_failed_bot_deletion_still_deletes_the_role(stubbed: Stubbed) -> None:
    """When DeleteBot fails after a failed build, DeleteRole is still called."""
    stubbed.build_error("ValidationException", "bad locale", 400)
    stubbed.lex_stub.add_client_error(
        "delete_bot",
        service_error_code="PreconditionFailedException",
        service_message="busy",
        http_status_code=412,
    )
    stubbed.iam_stub.add_response("delete_role", {}, {"RoleName": ANY})
    clock = FakeClock()

    with pytest.raises(stubbed.lex.exceptions.PreconditionFailedException):
        with stubbed.bot(clock):
            pass

    stubbed.iam_stub.assert_no_pending_responses()


def test_failed_bot_creation_still_deletes_the_role(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """When CreateBot fails after the role exists, DeleteRole is called and DeleteBot is not."""
    with _clients(monkeypatch) as s:
        s.lex_stub.add_client_error(
            "create_bot",
            service_error_code="ValidationException",
            service_message="bad bot",
            http_status_code=400,
        )
        s.iam_stub.add_response("delete_role", {}, {"RoleName": ANY})

        # No DeleteBot is queued, so a call to it would fail the stubber.
        with pytest.raises(s.lex.exceptions.ValidationException):
            with s.bot(FakeClock()):
                pass
