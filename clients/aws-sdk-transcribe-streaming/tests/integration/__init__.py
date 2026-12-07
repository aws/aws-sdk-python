# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

import asyncio
import logging
import random
import time
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import TYPE_CHECKING

import boto3
from botocore.config import Config
from aws_sdk_transcribe_streaming.aio.client import AsyncTranscribeStreamingClient
from aws_sdk_transcribe_streaming.aio.config import AsyncTranscribeStreamingConfig
from aws_sdk_transcribe_streaming.models import (
    BadRequestException,
    LimitExceededException,
)
from smithy_aws_core.aio.config import AsyncAwsConfigOverrides
from smithy_core.exceptions import CallError
from smithy_http.aio.interfaces import AsyncHTTPClient

# The stubs are a pyright-only test dependency; the annotations using them are
# never evaluated at runtime.
if TYPE_CHECKING:
    from types_boto3_iam import IAMClient
    from types_boto3_s3 import S3Client
    from types_boto3_sts import STSClient

AUDIO_FILE = Path(__file__).parent / "assets" / "test.wav"
REGION = "us-east-1"

_logger = logging.getLogger(__name__)

# Time, counted from the first session, during which a BadRequestException, which
# Transcribe returns until the new IAM role has propagated, starts a new session.
ROLE_PROPAGATION_TIMEOUT = 300.0
# Time, counted from the first session, during which a LimitExceededException or a
# throttle starts a new session. The last session can add up to SESSION_TIMEOUT.
# Builds that start together share the account's quota of concurrent MedicalScribe
# post-stream analytics jobs, 1 by default. 1500 s comes from a model, not a
# measurement: if each job holds the quota for about 11 s, 100 builds take 1100 s to
# pass through one job at a time, before the jittered waits. In the model's worst case
# the test ends 3343 s into the step, about 4 minutes before the 60 minute CodeBuild
# step timeout: the tests start 1321 s into the step, this wait starts 160 s later,
# the wait (1500 s), one more session (60 s) and the clinical note wait (300 s) run
# to their limits, and the teardown takes 2 s.
QUOTA_TIMEOUT = 1500.0
# The backoff: full jitter on a 5 s base that doubles up to 60 s, so builds that are
# refused at the same moment do not all try again at the same moment.
RETRY_BACKOFF_BASE = 5.0
RETRY_BACKOFF_CAP = 60.0
# Maximum time of one session, which takes about 8 s, the length of the audio file.
SESSION_TIMEOUT = 60.0


async def create_transcribe_client(
    region: str, *, transport: AsyncHTTPClient | None = None
) -> AsyncTranscribeStreamingClient:
    """Helper to create an AsyncTranscribeStreamingClient for a given region."""
    overrides: AsyncAwsConfigOverrides = {
        "endpoint_uri": f"https://transcribestreaming.{region}.amazonaws.com",
        "region": region,
    }
    if transport is not None:
        overrides["transport"] = transport
    return AsyncTranscribeStreamingClient(
        config=await AsyncTranscribeStreamingConfig.resolve(**overrides)
    )


# Runs that start together share the account's IAM request rate, and botocore's default
# of 3 attempts gives up on a throttle after waits of at most 3 s when no
# x-amz-retry-after header comes back. The standard mode retries throttles (Throttling,
# SlowDown, HTTP 429 and others) with full jitter on a 1 s base that doubles up to 20 s.
# With no x-amz-retry-after header in the responses, the 29 waits of 30 attempts add up
# to at most 511 s; that header can add up to 5 s to each wait. Transient errors, such
# as HTTP 500, 502, 503 and 504 or a lost connection, get up to the same 30 attempts on
# a 50 ms base. Set here, the mode and the count win over AWS_RETRY_MODE,
# AWS_MAX_ATTEMPTS and the profile.
_RETRY_CONFIG = Config(retries={"mode": "standard", "total_max_attempts": 30})


def create_boto3_clients(
    session: boto3.Session,
) -> tuple["IAMClient", "S3Client", "STSClient"]:
    """Create the boto3 IAM, S3 and STS clients of the HealthScribe fixture."""
    return (
        session.client("iam", config=_RETRY_CONFIG),
        session.client("s3", region_name=REGION, config=_RETRY_CONFIG),
        session.client("sts", config=_RETRY_CONFIG),
    )


def _retry_timeout(error: Exception) -> float | None:
    """How long ``retry_session`` retries the error, or None to raise it at once."""
    if isinstance(error, BadRequestException):
        return ROLE_PROPAGATION_TIMEOUT
    if isinstance(error, LimitExceededException):
        return QUOTA_TIMEOUT
    # ThrottlingException is not modeled in the error registry, so it surfaces as a
    # generic CallError with is_throttling_error=False. Match by error id in message.
    if isinstance(error, CallError) and "ThrottlingException" in str(error):
        return QUOTA_TIMEOUT
    return None


async def retry_session[T](
    run: Callable[[], Awaitable[T]],
    *,
    sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    clock: Callable[[], float] = time.monotonic,
    rand: Callable[[], float] = random.random,
    session_timeout: float = SESSION_TIMEOUT,
) -> T:
    """Repeats ``run`` while it raises an error that a wait can clear.

    A BadRequestException is retried up to ROLE_PROPAGATION_TIMEOUT, and a
    LimitExceededException or a throttle up to QUOTA_TIMEOUT. Each wait is
    ``rand() * min(RETRY_BACKOFF_BASE * 2 ** (n - 1), RETRY_BACKOFF_CAP)``, clamped to
    the time left before the error's timeout, counted from the first call.
    The first such error after its timeout is raised with a note. Any other error is
    raised at once, and a call that runs longer than ``session_timeout`` raises
    TimeoutError.
    """
    start = clock()
    attempts = 0
    while True:
        attempts += 1
        try:
            async with asyncio.timeout(session_timeout):
                return await run()
        except Exception as e:
            timeout = _retry_timeout(e)
            if timeout is None:
                raise
            elapsed = clock() - start
            remaining = timeout - elapsed
            if remaining <= 0:
                e.add_note(
                    f"retry_session gave up after {elapsed:.0f} s and {attempts} "
                    f"attempts, past its timeout of {timeout:.0f} s for this error"
                )
                raise
            wait = min(
                rand()
                * min(RETRY_BACKOFF_BASE * 2 ** (attempts - 1), RETRY_BACKOFF_CAP),
                remaining,
            )
            _logger.warning(
                "Session attempt %d failed, retrying in %.1f s: %r", attempts, wait, e
            )
            await sleep(wait)
