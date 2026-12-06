# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

import json
import random
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from typing import TYPE_CHECKING, Any, cast

import boto3
from botocore.config import Config
from botocore.exceptions import WaiterError
from aws_sdk_lex_runtime_v2.aio.client import AsyncLexRuntimeV2Client
from aws_sdk_lex_runtime_v2.aio.config import AsyncLexRuntimeV2Config
from smithy_aws_core.aio.config import AsyncAwsConfigOverrides
from smithy_http.aio.interfaces import AsyncHTTPClient
from retries import retry_on_quota

# The stubs are a pyright-only test dependency; the annotations using them are
# never evaluated at runtime.
if TYPE_CHECKING:
    from types_boto3_iam import IAMClient
    from types_boto3_lexv2_models import LexModelsV2Client
    from types_boto3_sts import STSClient

BOT_ALIAS_ID = "TSTALIASID"
LOCALE_ID = "en_US"
REGION = "us-east-1"


async def create_lex_client(
    region: str, *, transport: AsyncHTTPClient | None = None
) -> AsyncLexRuntimeV2Client:
    overrides: AsyncAwsConfigOverrides = {
        "endpoint_uri": f"https://runtime-v2-lex.{region}.amazonaws.com",
        "region": region,
    }
    if transport is not None:
        overrides["transport"] = transport
    return AsyncLexRuntimeV2Client(
        config=await AsyncLexRuntimeV2Config.resolve(**overrides)
    )


# Runs that start together share the account's IAM and Lex request rates, and botocore's
# default of 3 attempts gives up on a throttle after waits of at most 3 s when no
# x-amz-retry-after header comes back. The standard mode retries throttles (Throttling,
# ThrottlingException, HTTP 429 and others) with full jitter on a 1 s base that doubles
# up to 20 s. With no x-amz-retry-after header in the responses, the 29 waits of 30
# attempts add up to at most 511 s; that header can add up to 5 s to each wait.
# Transient errors, such as HTTP 500, 502, 503 and 504 or a lost connection, get up to
# the same 30 attempts on a 50 ms base. Set here, the mode and the count win over
# AWS_RETRY_MODE, AWS_MAX_ATTEMPTS and the profile.
_RETRY_CONFIG = Config(retries={"mode": "standard", "total_max_attempts": 30})


def create_boto3_clients(
    session: boto3.Session,
) -> tuple["IAMClient", "LexModelsV2Client", "STSClient"]:
    """Create the boto3 IAM, lexv2-models and STS clients of the bot fixture."""
    return (
        session.client("iam", config=_RETRY_CONFIG),
        session.client("lexv2-models", region_name=REGION, config=_RETRY_CONFIG),
        session.client("sts", config=_RETRY_CONFIG),
    )


# Tags applied to all resources so orphaned resources from interrupted
# test runs can be discovered and cleaned up.
_TAGS = [{"Key": "Purpose", "Value": "IntegTest"}]


def _create_lex_bot(
    iam_client: Any, lex_client: Any, sts_client: Any, role_name: str, bot_name: str
) -> str:
    """Create a Lex V2 bot and its IAM role, before any locale is added.

    Args:
        iam_client: A boto3 IAM client.
        lex_client: A boto3 lexv2-models client.
        sts_client: A boto3 STS client.
        role_name: The name of the IAM role to create for the bot.
        bot_name: The name of the Lex bot to create.

    Returns:
        The bot ID.
    """
    account_id = sts_client.get_caller_identity()["Account"]
    role_arn = f"arn:aws:iam::{account_id}:role/{role_name}"

    # Create IAM role for the bot
    trust_policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Effect": "Allow",
                "Principal": {"Service": "lexv2.amazonaws.com"},
                "Action": "sts:AssumeRole",
            }
        ],
    }
    iam_client.create_role(
        RoleName=role_name,
        AssumeRolePolicyDocument=json.dumps(trust_policy),
        Tags=_TAGS,
    )

    # Create bot
    response = lex_client.create_bot(
        botName=bot_name,
        roleArn=role_arn,
        dataPrivacy={"childDirected": False},
        # 5-minute idle timeout is sufficient for integration tests.
        idleSessionTTLInSeconds=300,
        botTags={t["Key"]: t["Value"] for t in _TAGS},
    )
    return response["botId"]


# The wait for the built locale. With 100 builds in one account, the locale of one bot
# was not built after the 35 polls of the default waiter (344 s), and the other 99
# locales were built in 20 s to 71 s; whether that build ended later is not known. The
# waiter gets 90 polls, 10 s apart, so that it ends near 900 s, the deadline of the
# quota wait before it.
_LOCALE_BUILD_POLL_SECONDS = 10
_LOCALE_BUILD_MAX_POLLS = 90


def _build_lex_bot(
    lex_client: Any,
    bot_id: str,
    *,
    sleep: Callable[[float], None] = time.sleep,
    clock: Callable[[], float] = time.monotonic,
    rand: Callable[[], float] = random.random,
) -> None:
    """Add a locale with a Greeting intent to the bot and build it.

    Args:
        lex_client: A boto3 lexv2-models client.
        bot_id: The bot ID.
        sleep: Waits between builds that hit the account's build quota.
        clock: Measures the time spent waiting for the quota.
        rand: Jitters the waits.
    """
    lex_client.get_waiter("bot_available").wait(botId=bot_id)

    # Create locale
    lex_client.create_bot_locale(
        botId=bot_id,
        botVersion="DRAFT",
        localeId=LOCALE_ID,
        # Required field. Confidence threshold (0-1) that determines when Lex
        # inserts AMAZON.FallbackIntent into the interpretations list.
        # 0.40 is a reasonable value for a simple test bot.
        nluIntentConfidenceThreshold=0.40,
    )
    lex_client.get_waiter("bot_locale_created").wait(
        botId=bot_id, botVersion="DRAFT", localeId=LOCALE_ID
    )

    # Create intent
    lex_client.create_intent(
        intentName="Greeting",
        botId=bot_id,
        botVersion="DRAFT",
        localeId=LOCALE_ID,
        sampleUtterances=[
            {"utterance": "Hello"},
            {"utterance": "Hi"},
            {"utterance": "Hey"},
        ],
        intentClosingSetting={
            "closingResponse": {
                "messageGroups": [
                    {
                        "message": {
                            "plainTextMessage": {"value": "Hello! How can I help you?"}
                        }
                    }
                ]
            },
            "active": True,
        },
    )

    # Build locale. The account allows 5 locale builds at a time, and runs that start
    # together share it. A build and its wait take about 30 s.
    def is_build_quota(error: Exception) -> bool:
        return isinstance(
            error, lex_client.exceptions.ServiceQuotaExceededException
        ) and "bot-locale-builds-per-account" in str(error)

    retry_on_quota(
        lambda: lex_client.build_bot_locale(
            botId=bot_id, botVersion="DRAFT", localeId=LOCALE_ID
        ),
        is_build_quota,
        sleep=sleep,
        clock=clock,
        rand=rand,
    )
    try:
        lex_client.get_waiter("bot_locale_built").wait(
            botId=bot_id,
            botVersion="DRAFT",
            localeId=LOCALE_ID,
            WaiterConfig={
                "Delay": _LOCALE_BUILD_POLL_SECONDS,
                "MaxAttempts": _LOCALE_BUILD_MAX_POLLS,
            },
        )
    except WaiterError as e:
        last_response = cast(dict[str, Any], e.last_response)
        status = last_response.get("botLocaleStatus")
        if status is None:
            e.add_note(
                f"The last DescribeBotLocale response of bot {bot_id} held no "
                "botLocaleStatus"
            )
        else:
            e.add_note(
                f"The last botLocaleStatus that Lex returned for bot {bot_id} "
                f"was {status}"
            )
        raise


def _delete_lex_bot(
    iam_client: Any, lex_client: Any, role_name: str, bot_id: str | None
) -> None:
    """Delete a Lex V2 bot and its associated IAM role.

    Args:
        iam_client: A boto3 IAM client.
        lex_client: A boto3 lexv2-models client.
        role_name: The name of the IAM role to delete.
        bot_id: The bot ID to delete, or None if creation failed.
    """
    try:
        if bot_id:
            lex_client.delete_bot(botId=bot_id, skipResourceInUseCheck=True)
    finally:
        # Deleted even when DeleteBot fails, so the role does not leak.
        try:
            iam_client.delete_role(RoleName=role_name)
        except iam_client.exceptions.NoSuchEntityException:
            pass


@contextmanager
def _lex_bot(
    iam_client: Any,
    lex_client: Any,
    sts_client: Any,
    unique_suffix: str,
    *,
    sleep: Callable[[float], None] = time.sleep,
    clock: Callable[[], float] = time.monotonic,
    rand: Callable[[], float] = random.random,
) -> Iterator[str]:
    """Yield the ID of a built bot, and delete the bot and its role on exit."""
    role_name = f"integ-test-lex-runtime-v2-role-{unique_suffix}"
    bot_name = f"integ-test-lex-runtime-v2-bot-{unique_suffix}"

    bot_id = None
    try:
        # Recorded before the build, so a failed build still deletes the bot.
        bot_id = _create_lex_bot(
            iam_client, lex_client, sts_client, role_name, bot_name
        )
        _build_lex_bot(lex_client, bot_id, sleep=sleep, clock=clock, rand=rand)
        yield bot_id
    finally:
        _delete_lex_bot(iam_client, lex_client, role_name, bot_id)
