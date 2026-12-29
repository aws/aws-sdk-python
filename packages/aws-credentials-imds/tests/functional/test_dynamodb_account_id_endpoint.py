# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""IMDS credentials through a real DynamoDB client, to the endpoint it sends to.

The account ID IMDS returns with the credentials selects DynamoDB's account-based
endpoint. Both IMDS and DynamoDB are mock HTTP clients, so nothing leaves the host.
"""

import json
from typing import Any

import pytest
from aws_credentials_imds.resolvers import IMDSCredentialsResolver
from aws_sdk_dynamodb.client import DynamoDBClient
from aws_sdk_dynamodb.config import DynamoDBConfig
from smithy_http.testing import MockHTTPClient

_ACCOUNT_ID = "123456789012"
_CREDENTIALS = {
    "Code": "Success",
    "AccessKeyId": "IMDS_AKID",
    "SecretAccessKey": "SECRET",
    "Token": "TOKEN",
    "Expiration": "2999-01-01T00:00:00Z",
}


def _imds(credentials: dict[str, Any]) -> MockHTTPClient:
    """Answer the token request, the role lookup and the credentials request."""
    imds = MockHTTPClient()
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
def test_imds_account_id_selects_the_dynamodb_endpoint(
    credentials: dict[str, Any], expected_host: str
) -> None:
    imds = _imds(credentials)
    dynamodb = MockHTTPClient()
    dynamodb.add_response(
        headers=[("content-type", "application/x-amz-json-1.0")], body=b"{}"
    )
    config = DynamoDBConfig.resolve(
        region="us-east-1",
        account_id_endpoint_mode="preferred",
        aws_credentials_identity_resolver=IMDSCredentialsResolver(http_client=imds),
        transport=dynamodb,
    )

    with DynamoDBClient(config) as client:
        client.list_tables()

    (request,) = dynamodb.captured_requests
    assert request.destination.host == expected_host
    assert imds.captured_requests[-1].fields["X-amzn-extended"].values == ["1"]
