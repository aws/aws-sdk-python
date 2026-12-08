# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Lambda integration tests, run in both sync and async modes."""

from aws_sdk_lambda.aio.client import AsyncLambdaClient
from aws_sdk_lambda.aio.config import AsyncLambdaConfig
from aws_sdk_lambda.client import LambdaClient
from aws_sdk_lambda.config import LambdaConfig
from recording import instrumented, instrumented_async, unique_hex

REGION = "us-west-2"

# Lets an interrupted run's leftovers be found and removed.
NAME_PREFIX = "aws-sdk-python-integ-"


def unique_name() -> str:
    return f"{NAME_PREFIX}{unique_hex()}"


async def create_async_client() -> AsyncLambdaClient:
    config = await AsyncLambdaConfig.resolve(region=REGION)
    return await instrumented_async(AsyncLambdaClient(config=config))


def create_sync_client() -> LambdaClient:
    config = LambdaConfig.resolve(region=REGION)
    return instrumented(LambdaClient(config=config))
