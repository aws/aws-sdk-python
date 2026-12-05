# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Pytest fixtures for Lex Runtime V2 integration tests.

Creates and tears down a Lex V2 bot with a Greeting intent once per
test session. All integration tests receive the bot_id via the
``lex_bot`` fixture.
"""

import uuid
from collections.abc import Iterator

import boto3
import pytest

from . import _lex_bot, create_boto3_clients


@pytest.fixture(scope="session")
def lex_bot() -> Iterator[str]:
    """Create a Lex bot for the test session and delete it after."""
    iam_client, lex_client, sts_client = create_boto3_clients(boto3.Session())

    with _lex_bot(iam_client, lex_client, sts_client, uuid.uuid4().hex[:16]) as bot_id:
        yield bot_id
