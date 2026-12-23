# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""IMDS credentials through a real DynamoDB client, to the endpoint it sends to.

The account ID IMDS returns with the credentials selects DynamoDB's account-based
endpoint. Both IMDS and DynamoDB are mock HTTP clients, so nothing leaves the host.
"""

import json
from typing import Any

import pytest
from aws_credentials_imds.aio.resolvers import AsyncIMDSCredentialsResolver
from aws_sdk_dynamodb.aio.client import AsyncDynamoDBClient
from aws_sdk_dynamodb.aio.config import AsyncDynamoDBConfig
from smithy_http.aio.testing import AsyncMockHTTPClient

_ACCOUNT_ID = "123456789012"
_CREDENTIALS = {
    "Code": "Success",
    "AccessKeyId": "IMDS_AKID",
    "SecretAccessKey": "SECRET",
    "Token": "TOKEN",
    "Expiration": "2999-01-01T00:00:00Z",
}


def _imds(credentials: dict[str, Any]) -> AsyncMockHTTPClient:
    """Answer the token request, the role lookup and the credentials request."""
    imds = AsyncMockHTTPClient()
    imds.add_response(body=b"imds-session-token")
    imds.add_response(body=b"imds-role")
    imds.add_response(body=json.dumps(credentials).encode())
    return imds


@pytest.mark.parametrize(
    ("credentials", "expected_host"),
    [
        (
            {**_CREDENTIALS, "AccountId": _ACCOUNT_ID},
            f"{_ACCOUNT_ID}.ddb.us-east-1.amazonaws.com",
        ),
        # Without an account ID, the preferred mode falls back to the standard endpoint.
        (_CREDENTIALS, "dynamodb.us-east-1.amazonaws.com"),
    ],
    ids=["with_account_id", "without_account_id"],
)
async def test_imds_account_id_selects_the_dynamodb_endpoint(
    credentials: dict[str, Any], expected_host: str
) -> None:
    imds = _imds(credentials)
    dynamodb = AsyncMockHTTPClient()
    dynamodb.add_response(
        headers=[("content-type", "application/x-amz-json-1.0")], body=b"{}"
    )
    config = await AsyncDynamoDBConfig.resolve(
        region="us-east-1",
        account_id_endpoint_mode="preferred",
        aws_credentials_identity_resolver=AsyncIMDSCredentialsResolver(
            http_client=imds
        ),
        transport=dynamodb,
    )

    async with AsyncDynamoDBClient(config) as client:
        await client.list_tables()

    (request,) = dynamodb.captured_requests
    assert request.destination.host == expected_host
    assert imds.captured_requests[-1].fields["X-amzn-extended"].values == ["1"]
