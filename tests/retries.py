# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
# pyright: strict

"""Backoff with jitter on the shared test account's limits, for live tests."""

import logging
import random
import time
from collections.abc import Callable

_logger = logging.getLogger(__name__)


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

    Each wait is ``rand() * min(backoff, cap)``, clamped to the time left before
    ``deadline`` seconds. The backoff starts at ``base`` and doubles after each wait,
    up to ``cap``. At the deadline the last error is raised. Any other error is raised
    at once.
    """
    start = clock()
    attempts = 0
    backoff = base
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
            wait = min(rand() * min(backoff, cap), remaining)
            _logger.warning(
                "Quota reached at attempt %d, retrying in %.1f s: %s", attempts, wait, e
            )
            sleep(wait)
            backoff = min(backoff * 2, cap)
