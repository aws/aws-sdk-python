# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Cognito Identity integration tests, run in both sync and async modes."""

from aws_sdk_cognito_identity.aio.client import AsyncCognitoIdentityClient
from aws_sdk_cognito_identity.aio.config import AsyncCognitoIdentityConfig
from aws_sdk_cognito_identity.client import CognitoIdentityClient
from aws_sdk_cognito_identity.config import CognitoIdentityConfig
from recording import instrumented, instrumented_async, unique_hex

REGION = "us-west-2"

# Lets an interrupted run's leftovers be found and removed.
NAME_PREFIX = "aws-sdk-python-integ-"


def unique_name() -> str:
    return f"{NAME_PREFIX}{unique_hex()}"


async def create_async_client() -> AsyncCognitoIdentityClient:
    config = await AsyncCognitoIdentityConfig.resolve(region=REGION)
    return await instrumented_async(AsyncCognitoIdentityClient(config=config))


def create_sync_client() -> CognitoIdentityClient:
    config = CognitoIdentityConfig.resolve(region=REGION)
    return instrumented(CognitoIdentityClient(config=config))
