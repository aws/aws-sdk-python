# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""The integration tests' wait on the Lex locale build quota, with stubbed boto3 clients."""

import logging
import time
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING, Any

import boto3
import pytest
from botocore.exceptions import WaiterError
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


def test_retries_the_quota_with_jittered_waits() -> None:
    """Two quota errors and then a success make 3 calls, waiting 15 s and 30 s."""
    clock = FakeClock()
    call = Outcomes(Quota(), Quota(), "built")

    result = retry_on_quota(
        call, _is_quota, sleep=clock.sleep, clock=clock, rand=lambda: 1.0
    )

    assert result == "built"
    assert call.count == 3
    assert clock.sleeps == [15.0, 30.0]


def test_logs_each_quota_wait(caplog: pytest.LogCaptureFixture) -> None:
    """Each wait is visible as a warning on the ``retries`` logger."""
    clock = FakeClock()
    call = Outcomes(Quota(), "built")

    with caplog.at_level(logging.WARNING, logger="retries"):
        retry_on_quota(
            call, _is_quota, sleep=clock.sleep, clock=clock, rand=lambda: 1.0
        )

    assert len([r for r in caplog.records if r.name == "retries"]) == 1


def test_makes_one_call_and_no_wait_without_the_quota(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """A call that succeeds is made once and logs nothing."""
    clock = FakeClock()
    call = Outcomes("built")

    with caplog.at_level(logging.WARNING, logger="retries"):
        retry_on_quota(call, _is_quota, sleep=clock.sleep, clock=clock)

    assert call.count == 1
    assert clock.sleeps == []
    assert [r for r in caplog.records if r.name == "retries"] == []


def test_raises_another_error_at_once() -> None:
    """An error that is not the quota is raised after 1 call."""
    clock = FakeClock()
    call = Outcomes(ValueError("other"))

    with pytest.raises(ValueError, match="other"):
        retry_on_quota(call, _is_quota, sleep=clock.sleep, clock=clock)

    assert call.count == 1
    assert clock.sleeps == []


def test_clamps_the_last_wait_and_raises_at_the_deadline() -> None:
    """A quota that never frees ends at the deadline exactly, with a note."""
    clock = FakeClock()
    call = Outcomes(Quota())

    with pytest.raises(Quota) as caught:
        retry_on_quota(
            call,
            _is_quota,
            deadline=900,
            sleep=clock.sleep,
            clock=clock,
            rand=lambda: 1.0,
        )

    # 15 + 30 + 14 * 60 = 885, so the last wait is clamped to the 15 s left.
    assert clock.sleeps == [15.0, 30.0, *[60.0] * 14, 15.0]
    assert clock.now == 900
    assert call.count == 18
    assert "18 attempts" in "".join(caught.value.__notes__)


@dataclass
class Stubbed:
    """Stubbed boto3 clients for the bot fixture, and their stubbers."""

    iam: Any
    lex: Any
    sts: Any
    iam_stub: Stubber
    lex_stub: Stubber

    def add_quota_error(self) -> None:
        self.lex_stub.add_client_error(
            "build_bot_locale",
            service_error_code="ServiceQuotaExceededException",
            service_message=QUOTA_MESSAGE,
            http_status_code=402,
        )

    def expect_teardown(self) -> None:
        self.lex_stub.add_response(
            "delete_bot",
            {"botId": BOT_ID, "botStatus": "Deleting"},
            {"botId": BOT_ID, "skipResourceInUseCheck": True},
        )
        self.iam_stub.add_response("delete_role", {}, {"RoleName": ANY})


@pytest.fixture
def stubbed(monkeypatch: pytest.MonkeyPatch) -> Iterator[Stubbed]:
    """Clients that answer from stubs and never reach a network, set up to create a bot."""
    monkeypatch.setenv("AWS_CONFIG_FILE", "/nonexistent")
    monkeypatch.setenv("AWS_SHARED_CREDENTIALS_FILE", "/nonexistent")
    monkeypatch.delenv("AWS_PROFILE", raising=False)
    monkeypatch.delenv("AWS_DEFAULT_PROFILE", raising=False)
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
        lex_stub.add_response("create_bot", {"botId": BOT_ID})
        lex_stub.add_response("describe_bot", {"botStatus": "Available"})
        lex_stub.add_response("create_bot_locale", {})
        lex_stub.add_response("describe_bot_locale", {"botLocaleStatus": "NotBuilt"})
        lex_stub.add_response("create_intent", {})
        yield Stubbed(iam, lex, sts, iam_stub, lex_stub)
        iam_stub.assert_no_pending_responses()
        lex_stub.assert_no_pending_responses()
        sts_stub.assert_no_pending_responses()


def test_bot_build_waits_out_the_quota(stubbed: Stubbed) -> None:
    """Two 402 quota errors at BuildBotLocale are waited out, and the bot is deleted after."""
    stubbed.add_quota_error()
    stubbed.add_quota_error()
    stubbed.lex_stub.add_response("build_bot_locale", {})
    stubbed.lex_stub.add_response("describe_bot_locale", {"botLocaleStatus": "Built"})
    stubbed.expect_teardown()
    clock = FakeClock()

    with _lex_bot(
        stubbed.iam,
        stubbed.lex,
        stubbed.sts,
        "suffix",
        sleep=clock.sleep,
        clock=clock,
        rand=lambda: 1.0,
    ) as bot_id:
        assert bot_id == BOT_ID

    assert clock.sleeps == [15.0, 30.0]


def test_failed_build_still_deletes_the_bot(stubbed: Stubbed) -> None:
    """A build that fails on another error raises it at once and still deletes the bot."""
    stubbed.lex_stub.add_client_error(
        "build_bot_locale",
        service_error_code="ValidationException",
        service_message="bad locale",
        http_status_code=400,
    )
    stubbed.expect_teardown()
    clock = FakeClock()

    with pytest.raises(stubbed.lex.exceptions.ValidationException):
        with _lex_bot(
            stubbed.iam,
            stubbed.lex,
            stubbed.sts,
            "suffix",
            sleep=clock.sleep,
            clock=clock,
        ):
            pass

    # DeleteBot and DeleteRole were called.
    stubbed.lex_stub.assert_no_pending_responses()
    stubbed.iam_stub.assert_no_pending_responses()
    assert clock.sleeps == []


@pytest.mark.parametrize(
    "message",
    [
        # Shares the prefix bot-locale-builds with the build quota.
        "Validation failed for quota bot-locale-builds-per-bot. The maximum is 5.",
        # The build quota's name in another letter case.
        "Validation failed for quota BOT-LOCALE-BUILDS-PER-ACCOUNT. The maximum is 5.",
    ],
)
def test_another_quota_is_raised_at_once(stubbed: Stubbed, message: str) -> None:
    """A ServiceQuotaExceededException for another quota is not waited out."""
    stubbed.lex_stub.add_client_error(
        "build_bot_locale",
        service_error_code="ServiceQuotaExceededException",
        service_message=message,
        http_status_code=402,
    )
    stubbed.expect_teardown()
    clock = FakeClock()

    with pytest.raises(stubbed.lex.exceptions.ServiceQuotaExceededException):
        with _lex_bot(
            stubbed.iam,
            stubbed.lex,
            stubbed.sts,
            "suffix",
            sleep=clock.sleep,
            clock=clock,
        ):
            pass

    stubbed.lex_stub.assert_no_pending_responses()
    stubbed.iam_stub.assert_no_pending_responses()
    assert clock.sleeps == []


def test_failed_bot_deletion_still_deletes_the_role(stubbed: Stubbed) -> None:
    """When DeleteBot fails after a failed build, DeleteRole is still called."""
    stubbed.lex_stub.add_client_error(
        "build_bot_locale",
        service_error_code="ValidationException",
        service_message="bad locale",
        http_status_code=400,
    )
    stubbed.lex_stub.add_client_error(
        "delete_bot",
        service_error_code="PreconditionFailedException",
        service_message="busy",
        http_status_code=412,
    )
    stubbed.iam_stub.add_response("delete_role", {}, {"RoleName": ANY})
    clock = FakeClock()

    with pytest.raises(stubbed.lex.exceptions.PreconditionFailedException) as caught:
        with _lex_bot(
            stubbed.iam,
            stubbed.lex,
            stubbed.sts,
            "suffix",
            sleep=clock.sleep,
            clock=clock,
        ):
            pass

    # The build error stays in the chain, and the role was deleted.
    assert isinstance(
        caught.value.__context__, stubbed.lex.exceptions.ValidationException
    )
    stubbed.lex_stub.assert_no_pending_responses()
    stubbed.iam_stub.assert_no_pending_responses()
    assert clock.sleeps == []


def test_build_that_never_gets_the_quota_still_deletes_the_bot(
    stubbed: Stubbed,
) -> None:
    """A quota that lasts past the deadline raises the quota error and deletes the bot."""
    for _ in range(18):
        stubbed.add_quota_error()
    stubbed.expect_teardown()
    clock = FakeClock()

    with pytest.raises(stubbed.lex.exceptions.ServiceQuotaExceededException):
        with _lex_bot(
            stubbed.iam,
            stubbed.lex,
            stubbed.sts,
            "suffix",
            sleep=clock.sleep,
            clock=clock,
            rand=lambda: 1.0,
        ):
            pass

    stubbed.lex_stub.assert_no_pending_responses()
    stubbed.iam_stub.assert_no_pending_responses()
    assert clock.now == 900


def test_failed_bot_creation_still_deletes_the_role(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """When CreateBot fails after the role exists, DeleteRole is called and DeleteBot is not."""
    monkeypatch.setenv("AWS_CONFIG_FILE", "/nonexistent")
    monkeypatch.setenv("AWS_SHARED_CREDENTIALS_FILE", "/nonexistent")
    monkeypatch.delenv("AWS_PROFILE", raising=False)
    monkeypatch.delenv("AWS_DEFAULT_PROFILE", raising=False)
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
        lex_stub.add_client_error(
            "create_bot",
            service_error_code="ValidationException",
            service_message="bad bot",
            http_status_code=400,
        )
        iam_stub.add_response("delete_role", {}, {"RoleName": ANY})

        with pytest.raises(lex.exceptions.ValidationException):
            with _lex_bot(iam, lex, sts, "suffix"):
                pass

        # No DeleteBot was queued, so a call to it would fail the stubber.
        iam_stub.assert_no_pending_responses()
        lex_stub.assert_no_pending_responses()


@pytest.fixture
def waiter_sleeps(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    """Records the waits of botocore's waiters, which call time.sleep, instead of
    waiting.
    """
    recorded: list[float] = []
    monkeypatch.setattr(time, "sleep", recorded.append)
    return recorded


def _build_with_polls(stubbed: Stubbed, polls: list[dict[str, str]]) -> None:
    """Lex accepts the build, and each DescribeBotLocale poll of its wait answers in
    turn.
    """
    stubbed.lex_stub.add_response("build_bot_locale", {})
    for poll in polls:
        stubbed.lex_stub.add_response("describe_bot_locale", poll)


def _run_fixture(stubbed: Stubbed) -> None:
    clock = FakeClock()
    with _lex_bot(
        stubbed.iam, stubbed.lex, stubbed.sts, "suffix", sleep=clock.sleep, clock=clock
    ):
        pass
    assert clock.sleeps == []


def test_locale_build_waits_past_the_35_polls_of_the_default_waiter(
    stubbed: Stubbed, waiter_sleeps: list[float]
) -> None:
    """36 polls that read Building and then one that reads Built pass: the wait has 90
    polls, and the default waiter stops at 35.
    """
    _build_with_polls(
        stubbed, [{"botLocaleStatus": "Building"}] * 36 + [{"botLocaleStatus": "Built"}]
    )
    stubbed.expect_teardown()

    _run_fixture(stubbed)

    # The 37 polls were all made: the stubber holds no answer that was not used.
    stubbed.lex_stub.assert_no_pending_responses()
    assert waiter_sleeps == [10] * 36


def test_locale_build_that_never_ends_raises_after_90_polls_with_the_last_status(
    stubbed: Stubbed, waiter_sleeps: list[float]
) -> None:
    """A locale that never reads Built ends the wait after 90 polls with the
    WaiterError of botocore, a note with the last status, and the bot and the role
    deleted.
    """
    _build_with_polls(stubbed, [{"botLocaleStatus": "ReadyExpressTesting"}] * 90)
    stubbed.expect_teardown()

    with pytest.raises(WaiterError) as caught:
        _run_fixture(stubbed)

    assert "Max attempts exceeded" in str(caught.value)
    assert "ReadyExpressTesting" in "".join(caught.value.__notes__)
    assert waiter_sleeps == [10] * 89
    # DeleteBot and DeleteRole were called.
    stubbed.lex_stub.assert_no_pending_responses()
    stubbed.iam_stub.assert_no_pending_responses()


def test_failed_locale_build_ends_the_wait_at_that_poll(
    stubbed: Stubbed, waiter_sleeps: list[float]
) -> None:
    """The status Failed at poll 2 ends the wait at that poll, with a note that names
    Failed, and the bot is still deleted.
    """
    _build_with_polls(
        stubbed, [{"botLocaleStatus": "Building"}, {"botLocaleStatus": "Failed"}]
    )
    stubbed.expect_teardown()

    with pytest.raises(WaiterError) as caught:
        _run_fixture(stubbed)

    assert "Failed" in "".join(caught.value.__notes__)
    assert waiter_sleeps == [10]
    stubbed.lex_stub.assert_no_pending_responses()
    stubbed.iam_stub.assert_no_pending_responses()


def test_note_says_when_the_last_poll_holds_no_status(
    stubbed: Stubbed, waiter_sleeps: list[float]
) -> None:
    """When the polls hold no botLocaleStatus, the note of the WaiterError says so."""
    _build_with_polls(stubbed, [{}] * 90)
    stubbed.expect_teardown()

    with pytest.raises(WaiterError) as caught:
        _run_fixture(stubbed)

    assert "held no botLocaleStatus" in "".join(caught.value.__notes__)
    assert waiter_sleeps == [10] * 89
