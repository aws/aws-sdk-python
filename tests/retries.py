# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
# pyright: strict

"""Backoff with jitter on the shared test account's limits, for live tests.

TODO: remove the retry strategies when the pins move to a smithy-python release with
smithy-lang/smithy-python#955. Until then an unmodeled HTTP 400 throttle reaches the
client as a plain CallError that is not retry safe, so the standard strategy never
retries it, whatever max_attempts is.
"""

import logging
import random
import re
import time
from collections.abc import Callable
from dataclasses import dataclass

from smithy_core.exceptions import CallError, RetryError
from smithy_core.interfaces.retries import RetryBackoffStrategy, RetryToken
from smithy_core.retries import (
    ExponentialBackoffJitterType,
    ExponentialRetryBackoffStrategy,
    StandardRetryQuota,
    StandardRetryStrategy,
    StandardRetryToken,
)

_logger = logging.getLogger(__name__)


def _query_throttle(namespace: str) -> re.Pattern[str]:
    # The released pipeline attaches response_metadata only after the retry loop, so
    # the status reads None when the strategy decides, and the error keeps no body or
    # code. The message is the only signal. IAM and RDS both send an awsQuery
    # ErrorResponse with the code Throttling that neither of them models.
    return re.compile(
        rf"Unknown error for operation com\.amazonaws\.{namespace}#\w+"
        r" - status: 400, code: Throttling"
    )


_IAM_THROTTLE = _query_throttle("iam")
_RDS_THROTTLE = _query_throttle("rds")

# Connect Health answers a throttle with an HTTP 429 TooManyRequestsException, which
# the client package does not model, so the client raises a plain CallError that
# names the error id.
_CONNECTHEALTH_THROTTLE = re.compile(
    r"Unknown error for operation com\.amazonaws\.connecthealth#\w+"
    r" - status: \d+ - id: com\.amazonaws\.connecthealth#TooManyRequestsException"
    r"(?: - reason: .*)?"
)

# DynamoDB models ThrottlingException only on data plane operations. A control plane
# throttle names a ThrottlingException in its body, and the released client drops a
# body type the operation does not model, so an unmodeled 400 on these operations with
# no x-amzn-errortype header matches, a real validation error too (up to 6 attempts).
_DYNAMODB_CONTROL_PLANE_THROTTLE = re.compile(
    r"Unknown error for operation com\.amazonaws\.dynamodb#"
    r"(?:CreateTable|DeleteTable|DescribeTable|ListTagsOfResource|TagResource)"
    r" - status: 400(?: - reason: .*)?"
)

# The standard strategy's backoff for throttles: full jitter, 1 s base, 20 s cap.
_THROTTLE_BACKOFF_SCALE = 1.0
_MAX_BACKOFF = 20.0

# Test only. A throttle retry takes 5 of the default quota's 500 tokens, and a call that
# gives up returns none of them, so a client that is throttled on many calls would stop
# retrying long before its attempt cap.
_RETRY_QUOTA_CAPACITY = 10_000


@dataclass(kw_only=True)
class _ThrottleRetryToken(StandardRetryToken):
    """A retry token that also carries the count of failed attempts of the call whose
    error was not a throttle.
    """

    other_errors: int = 0


class ThrottleRetryStrategy(StandardRetryStrategy):
    """Retries the throttles that ``is_throttle`` names with the SDK's throttle backoff.

    A matched error is marked retry safe and as a throttle, and gets up to
    ``throttle_max_attempts`` attempts. A retry-safe error that is not a throttle is
    retried while fewer than ``max_attempts`` minus 1 such errors came before it in the
    call, and its backoff counts only those errors: the retries of throttles are not
    part of that count. A call makes at most ``throttle_max_attempts`` attempts in all.
    ``max_attempts`` is the count the client uses today with max_attempts and
    retry_mode unset, in the environment (AWS_MAX_ATTEMPTS, AWS_RETRY_MODE) and in the
    profile. A client with this strategy still reads and validates those settings but
    no longer applies them to retries.
    """

    def __init__(
        self,
        *,
        is_throttle: Callable[[CallError], bool],
        max_attempts: int,
        throttle_max_attempts: int,
        backoff_strategy: RetryBackoffStrategy | None = None,
        random: Callable[[], float] = random.random,
    ) -> None:
        super().__init__(
            backoff_strategy=backoff_strategy,
            throttling_backoff_strategy=ExponentialRetryBackoffStrategy(
                backoff_scale_value=_THROTTLE_BACKOFF_SCALE,
                max_backoff=_MAX_BACKOFF,
                jitter_type=ExponentialBackoffJitterType.FULL,
                random=random,
            ),
            max_attempts=throttle_max_attempts,
            retry_quota=StandardRetryQuota(initial_capacity=_RETRY_QUOTA_CAPACITY),
        )
        self._is_throttle = is_throttle
        self._default_max_attempts = max_attempts

    def refresh_retry_token_for_retry(
        self, *, token_to_renew: RetryToken, error: Exception
    ) -> StandardRetryToken:
        attempts = token_to_renew.retry_count + 1
        other_errors = (
            token_to_renew.other_errors
            if isinstance(token_to_renew, _ThrottleRetryToken)
            else 0
        )
        if not (isinstance(error, CallError) and self._is_throttle(error)):
            other_errors += 1
            if attempts >= self.max_attempts:
                raise RetryError(
                    f"Reached maximum number of allowed attempts: {self.max_attempts}"
                ) from error
            if other_errors >= self._default_max_attempts:
                raise RetryError(
                    f"Reached maximum number of allowed attempts: {self._default_max_attempts}"
                ) from error
            # The backoff of this error counts only the errors that are not throttles.
            own = super().refresh_retry_token_for_retry(
                token_to_renew=StandardRetryToken(
                    retry_count=other_errors - 1, retry_delay=0
                ),
                error=error,
            )
            return _ThrottleRetryToken(
                retry_count=attempts,
                retry_delay=own.retry_delay,
                quota_acquired=own.quota_acquired,
                other_errors=other_errors,
            )

        error.is_retry_safe = True
        error.is_throttling_error = True
        try:
            token = super().refresh_retry_token_for_retry(
                token_to_renew=token_to_renew, error=error
            )
        except RetryError as retry_error:
            error.add_note(
                f"tests/retries.py retried this as a possible throttle and gave up "
                f"after {attempts} attempts: {retry_error}. An unmodeled error with the "
                f"same message is retried the same way (smithy-python#955)"
            )
            raise
        _logger.warning(
            "Retrying attempt %d as a throttle in %.1f s: %s",
            attempts,
            token.retry_delay,
            error.message,
        )
        return _ThrottleRetryToken(
            retry_count=token.retry_count,
            retry_delay=token.retry_delay,
            quota_acquired=token.quota_acquired,
            other_errors=other_errors,
        )


def is_iam_throttle(error: CallError) -> bool:
    """Whether the error is IAM's unmodeled ``Throttling`` HTTP 400."""
    return type(error) is CallError and bool(_IAM_THROTTLE.fullmatch(error.message))


def is_rds_throttle(error: CallError) -> bool:
    """Whether the error is RDS's unmodeled ``Throttling`` HTTP 400."""
    return type(error) is CallError and bool(_RDS_THROTTLE.fullmatch(error.message))


def is_connecthealth_throttle(error: CallError) -> bool:
    """Whether the error is Connect Health's unmodeled ``TooManyRequestsException``."""
    return type(error) is CallError and bool(
        _CONNECTHEALTH_THROTTLE.fullmatch(error.message)
    )


def is_dynamodb_control_plane_throttle(error: CallError) -> bool:
    """Whether the error is an unmodeled HTTP 400 on one of the five DynamoDB control
    plane operations that the integration tests call.
    """
    return type(error) is CallError and bool(
        _DYNAMODB_CONTROL_PLANE_THROTTLE.fullmatch(error.message)
    )


# IAM and RDS give a throttle 30 attempts. With 100 builds in one account, RDS throttled
# calls for about 210 s; the waits of 30 attempts add up to 255.5 s on average.
def iam_retry_strategy(
    *, random: Callable[[], float] = random.random
) -> ThrottleRetryStrategy:
    """A new strategy for one IAM client: 30 attempts on a throttle.

    With no x-amz-retry-after in the responses, the throttle waits add up to at most
    511 s; that header can add up to 5 s to each wait.

    Other errors keep the standard defaults of 3 attempts and a 50 ms backoff base, the
    counts of a client with max_attempts and retry_mode unset in the environment
    (AWS_MAX_ATTEMPTS, AWS_RETRY_MODE) and in the profile. A client with this strategy
    still reads and validates those settings but no longer applies them to retries.
    """
    return ThrottleRetryStrategy(
        is_throttle=is_iam_throttle,
        max_attempts=3,
        throttle_max_attempts=30,
        backoff_strategy=ExponentialRetryBackoffStrategy(
            backoff_scale_value=0.05,
            max_backoff=_MAX_BACKOFF,
            jitter_type=ExponentialBackoffJitterType.FULL,
            random=random,
        ),
        random=random,
    )


def rds_retry_strategy(
    *, random: Callable[[], float] = random.random
) -> ThrottleRetryStrategy:
    """A new strategy for one RDS client: 30 attempts on a throttle.

    By default, RDS meters every API action of an account and Region in one token
    bucket that refills 12 tokens a second, so a throttle clears once the callers back
    off. With no x-amz-retry-after in the responses, the throttle waits add up to at
    most 511 s; that header can add up to 5 s to each wait.

    Other errors keep the standard defaults of 3 attempts and a 50 ms backoff base, the
    counts of a client with max_attempts and retry_mode unset in the environment
    (AWS_MAX_ATTEMPTS, AWS_RETRY_MODE) and in the profile. A client with this strategy
    still reads and validates those settings but no longer applies them to retries.
    """
    return ThrottleRetryStrategy(
        is_throttle=is_rds_throttle,
        max_attempts=3,
        throttle_max_attempts=30,
        backoff_strategy=ExponentialRetryBackoffStrategy(
            backoff_scale_value=0.05,
            max_backoff=_MAX_BACKOFF,
            jitter_type=ExponentialBackoffJitterType.FULL,
            random=random,
        ),
        random=random,
    )


def connecthealth_retry_strategy(
    *, random: Callable[[], float] = random.random
) -> ThrottleRetryStrategy:
    """A new strategy for one Connect Health client: 30 attempts on a throttle.

    With 100 builds in one account, one build was throttled on each of the 3 attempts
    of DeactivateSubscription in the teardown, and its domain stayed in the account,
    which can hold 10 domains. With no x-amz-retry-after in the responses, the throttle
    waits add up to at most 511 s; that header can add up to 5 s to each wait.

    Other errors keep the standard defaults of 3 attempts and a 50 ms backoff base, the
    counts of a client with max_attempts and retry_mode unset in the environment
    (AWS_MAX_ATTEMPTS, AWS_RETRY_MODE) and in the profile. A client with this strategy
    still reads and validates those settings but no longer applies them to retries.
    """
    return ThrottleRetryStrategy(
        is_throttle=is_connecthealth_throttle,
        max_attempts=3,
        throttle_max_attempts=30,
        backoff_strategy=ExponentialRetryBackoffStrategy(
            backoff_scale_value=0.05,
            max_backoff=_MAX_BACKOFF,
            jitter_type=ExponentialBackoffJitterType.FULL,
            random=random,
        ),
        random=random,
    )


def dynamodb_retry_strategy(
    *, random: Callable[[], float] = random.random
) -> ThrottleRetryStrategy:
    """A new strategy for one DynamoDB client: 6 attempts on a throttle.

    With no x-amz-retry-after in the responses, the throttle waits add up to at most
    31 s; that header can add up to 5 s to each wait.

    Other errors keep DynamoDB's defaults of 4 attempts and a 25 ms backoff base, the
    counts of a client with max_attempts and retry_mode unset in the environment
    (AWS_MAX_ATTEMPTS, AWS_RETRY_MODE) and in the profile. A client with this strategy
    still reads and validates those settings but no longer applies them to retries.
    """
    return ThrottleRetryStrategy(
        is_throttle=is_dynamodb_control_plane_throttle,
        max_attempts=4,
        throttle_max_attempts=6,
        backoff_strategy=ExponentialRetryBackoffStrategy(
            backoff_scale_value=0.025,
            max_backoff=_MAX_BACKOFF,
            jitter_type=ExponentialBackoffJitterType.FULL,
            random=random,
        ),
        random=random,
    )


def retry_on_quota[T](
    call: Callable[[], T],
    is_quota: Callable[[Exception], bool],
    *,
    base: float = 15.0,
    cap: float = 60.0,
    deadline: float = 900.0,
    sleep: Callable[[float], None] = time.sleep,
    clock: Callable[[], float] = time.monotonic,
    rand: Callable[[], float] = random.random,
) -> T:
    """Repeats ``call`` while it raises an error that ``is_quota`` accepts.

    Each wait is ``rand() * min(base * 2 ** (n - 1), cap)``, clamped to the time left
    before ``deadline`` seconds. At the deadline the last error is raised. Any other
    error is raised at once.
    """
    start = clock()
    attempts = 0
    while True:
        attempts += 1
        try:
            return call()
        except Exception as e:
            if not is_quota(e):
                raise
            elapsed = clock() - start
            remaining = deadline - elapsed
            if remaining <= 0:
                e.add_note(
                    f"tests/retries.py waited {elapsed:.0f} s over {attempts} attempts "
                    f"for the quota, up to its deadline of {deadline:.0f} s"
                )
                raise
            wait = min(rand() * min(base * 2 ** (attempts - 1), cap), remaining)
            _logger.warning(
                "Quota reached at attempt %d, retrying in %.1f s: %s", attempts, wait, e
            )
            sleep(wait)
