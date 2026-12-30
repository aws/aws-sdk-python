# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Predict is sent to the endpoint named by its PredictEndpoint."""

from aws_sdk_machine_learning.aio.client import AsyncMachineLearningClient
from aws_sdk_machine_learning.aio.config import AsyncMachineLearningConfig
from aws_sdk_machine_learning.client import MachineLearningClient
from aws_sdk_machine_learning.config import MachineLearningConfig
from smithy_test import mock
from smithy_test.aio import mock_async

REGION = "us-east-1"
PREDICT_HOST = "realtime.machinelearning.us-east-1.amazonaws.com"


def create_client() -> MachineLearningClient:
    return MachineLearningClient(MachineLearningConfig.resolve(region=REGION))


def test_predict_is_sent_to_predict_endpoint() -> None:
    """Predict goes to the host of PredictEndpoint, and is signed there."""
    client = create_client()
    with mock(client) as controller:
        controller.expect_request(method="POST", hostname=PREDICT_HOST, path="/")

        client.predict(
            ml_model_id="ml-123",
            record={"a": "1"},
            predict_endpoint=f"https://{PREDICT_HOST}",
        )

        request = controller.requests[0]
        assert request.destination.scheme == "https"
        assert "authorization" in request.fields


def test_other_operations_use_the_service_endpoint() -> None:
    """Operations other than Predict go to the regional endpoint."""
    client = create_client()
    with mock(client) as controller:
        controller.expect_request(hostname="machinelearning.us-east-1.amazonaws.com")

        client.get_ml_model(ml_model_id="ml-123")


async def test_async_client_sends_predict_to_predict_endpoint() -> None:
    """The async client sends Predict to PredictEndpoint too."""
    config = await AsyncMachineLearningConfig.resolve(region=REGION)
    async with AsyncMachineLearningClient(config) as client:
        async with await mock_async(client) as controller:
            controller.expect_request(hostname=PREDICT_HOST)

            await client.predict(
                ml_model_id="ml-123",
                record={"a": "1"},
                predict_endpoint=f"https://{PREDICT_HOST}/",
            )
