# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Live DynamoDB integration tests, written once and run in both sync and async modes."""

import uuid

from aws_sdk_dynamodb.aio.client import AsyncDynamoDBClient
from aws_sdk_dynamodb.aio.config import AsyncDynamoDBConfig
from aws_sdk_dynamodb.client import DynamoDBClient
from aws_sdk_dynamodb.config import DynamoDBConfig
from aws_sdk_dynamodb.models import (
    AttributeDefinition,
    BillingMode,
    CreateTableInput,
    KeySchemaElement,
    KeyType,
    ScalarAttributeType,
    Tag,
)
from waiters import WaiterSettings

REGION = "us-west-2"

# Lets an interrupted run's leftovers be found and removed.
TABLE_PREFIX = "aws-sdk-python-integ-"

HASH_KEY = "pk"
RANGE_KEY = "sk"

# The modeled table waiters start at 20 seconds between attempts; new tables settle sooner.
TABLE_WAITER_SETTINGS: WaiterSettings = {
    "max_wait_time": 600.0,
    "min_delay": 2.0,
    "max_delay": 10.0,
}


def unique_table_name() -> str:
    return f"{TABLE_PREFIX}{uuid.uuid4().hex[:16]}"


def table_input(name: str) -> CreateTableInput:
    """A pay-per-request table with a string hash and range key."""
    return CreateTableInput(
        table_name=name,
        attribute_definitions=[
            AttributeDefinition(
                attribute_name=HASH_KEY, attribute_type=ScalarAttributeType.S
            ),
            AttributeDefinition(
                attribute_name=RANGE_KEY, attribute_type=ScalarAttributeType.S
            ),
        ],
        key_schema=[
            KeySchemaElement(attribute_name=HASH_KEY, key_type=KeyType.HASH),
            KeySchemaElement(attribute_name=RANGE_KEY, key_type=KeyType.RANGE),
        ],
        billing_mode=BillingMode.PAY_PER_REQUEST,
        tags=[Tag(key="Purpose", value="IntegTest")],
    )


async def create_async_client() -> AsyncDynamoDBClient:
    config = await AsyncDynamoDBConfig.resolve(region=REGION)
    return AsyncDynamoDBClient(config=config)


def create_sync_client() -> DynamoDBClient:
    config = DynamoDBConfig.resolve(region=REGION)
    return DynamoDBClient(config=config)
