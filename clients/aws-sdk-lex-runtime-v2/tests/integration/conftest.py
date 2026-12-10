# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Pytest fixtures for Lex Runtime V2 integration tests.

Creates and tears down a Lex V2 bot with a Greeting intent once per
test session. All integration tests receive the bot_id via the
``lex_bot`` fixture.
"""

import uuid
from collections.abc import Iterator
from typing import TYPE_CHECKING

import boto3
import pytest
from recording import (
    pytest_configure as pytest_configure,
    pytest_runtest_makereport as pytest_runtest_makereport,
    recording_scope as recording_scope,
)

# The stubs are a pyright-only test dependency; the annotations using them are
# on local variables, which are never evaluated at runtime.
if TYPE_CHECKING:
    from types_boto3_iam import IAMClient
    from types_boto3_lexv2_models import LexModelsV2Client
    from types_boto3_sts import STSClient

from . import REGION, _lex_bot


@pytest.fixture(scope="session")
def lex_bot() -> Iterator[str]:
    """Create a Lex bot for the test session and delete it after."""
    iam_client: IAMClient = boto3.client("iam")
    lex_client: LexModelsV2Client = boto3.client("lexv2-models", region_name=REGION)
    sts_client: STSClient = boto3.client("sts")

    with _lex_bot(iam_client, lex_client, sts_client, uuid.uuid4().hex[:16]) as bot_id:
        yield bot_id
