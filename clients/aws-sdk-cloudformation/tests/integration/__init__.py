# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Live CloudFormation integration tests, written once and run in both sync and async modes."""

import json
import uuid

from aws_sdk_cloudformation.aio.client import AsyncCloudFormationClient
from aws_sdk_cloudformation.aio.config import AsyncCloudFormationConfig
from aws_sdk_cloudformation.client import CloudFormationClient
from aws_sdk_cloudformation.config import CloudFormationConfig
from waiters import WaiterSettings

REGION = "us-west-2"

# Lets an interrupted run's leftovers be found and removed.
STACK_PREFIX = "aws-sdk-python-integ-"

# The modeled stack waiters start at 30 seconds between attempts; a one-queue stack settles sooner.
STACK_WAITER_SETTINGS: WaiterSettings = {
    "max_wait_time": 600.0,
    "min_delay": 3.0,
    "max_delay": 15.0,
}

QUEUE_TEMPLATE = json.dumps(
    {
        "Description": "aws-sdk-python integration test",
        "Parameters": {"Delay": {"Type": "Number", "Default": 0}},
        "Resources": {
            "Queue": {
                "Type": "AWS::SQS::Queue",
                "Properties": {"DelaySeconds": {"Ref": "Delay"}},
            }
        },
        "Outputs": {"QueueUrl": {"Value": {"Ref": "Queue"}}},
    }
)

# A fifo-suffixed name without FifoQueue=true is rejected by SQS during creation.
FAILING_TEMPLATE = json.dumps(
    {
        "Resources": {
            "Queue": {
                "Type": "AWS::SQS::Queue",
                "Properties": {"QueueName": "aws-sdk-python-integ-invalid.fifo"},
            }
        }
    }
)


def unique_stack_name() -> str:
    return f"{STACK_PREFIX}{uuid.uuid4().hex[:16]}"


async def create_async_client() -> AsyncCloudFormationClient:
    config = await AsyncCloudFormationConfig.resolve(region=REGION)
    return AsyncCloudFormationClient(config=config)


def create_sync_client() -> CloudFormationClient:
    config = CloudFormationConfig.resolve(region=REGION)
    return CloudFormationClient(config=config)
