#  Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
#  SPDX-License-Identifier: Apache-2.0

import json
import re
from urllib.parse import parse_qs

from smithy_core.aio.utils import read_streaming_blob_async
from smithy_core.utils import read_streaming_blob
from smithy_http import HTTPResponse
from smithy_http.aio.testing import AsyncMockHTTPClient
from smithy_http.interfaces import HTTPRequest, HTTPRequestConfiguration
from smithy_http.testing import MockHTTPClient

REFRESHED_ACCESS_TOKEN = "refreshed-access-token"
REFRESHED_REFRESH_TOKEN = "refreshed-refresh-token"

_LIST_BUCKETS_RESPONSE = (
    b"<ListAllMyBucketsResult><Buckets/><Owner><ID>owner</ID></Owner>"
    b"</ListAllMyBucketsResult>"
)
_CREATE_TOKEN_RESPONSE = json.dumps(
    {
        "accessToken": REFRESHED_ACCESS_TOKEN,
        "tokenType": "Bearer",
        "expiresIn": 28800,
        "refreshToken": REFRESHED_REFRESH_TOKEN,
    }
).encode()
_JSON = [("content-type", "application/json")]


class CredentialSourceTransport(MockHTTPClient):
    """Answers SSO, SSO OIDC, STS, and S3 with recognizable values."""

    def send(
        self,
        request: HTTPRequest,
        *,
        request_config: HTTPRequestConfiguration | None = None,
    ) -> HTTPResponse:
        body = read_streaming_blob(request.body)
        # Reading consumed the body, and the pipeline still sends this request.
        request.body = body
        self.add_response(*_answer(request, body))
        return super().send(request, request_config=request_config)


class AsyncCredentialSourceTransport(AsyncMockHTTPClient):
    """Answers SSO, SSO OIDC, STS, and S3 with recognizable values."""

    async def send(
        self,
        request: HTTPRequest,
        *,
        request_config: HTTPRequestConfiguration | None = None,
    ) -> HTTPResponse:
        body = await read_streaming_blob_async(request.body)
        # Reading consumed the body, and the pipeline still sends this request.
        request.body = body
        self.add_response(*_answer(request, body))
        return await super().send(request, request_config=request_config)


def signing_access_key(transport: MockHTTPClient | AsyncMockHTTPClient) -> str:
    """Return the access key the last request was signed with."""
    request = transport.captured_requests[-1]
    for field in request.fields:
        if field.name.lower() == "authorization":
            match = re.search(r"Credential=([^/]+)/", field.values[0])
            assert match is not None, field.values[0]
            return match.group(1)
    raise AssertionError("the last request wasn't signed")


def requests_to(
    transport: MockHTTPClient | AsyncMockHTTPClient, host_prefix: str
) -> list[HTTPRequest]:
    """Return the captured requests sent to hosts with the prefix."""
    return [
        request
        for request in transport.captured_requests
        if request.destination.host.startswith(host_prefix)
    ]


def _answer(
    request: HTTPRequest, body: bytes
) -> tuple[int, list[tuple[str, str]], bytes]:
    host = request.destination.host
    if host.startswith("portal.sso."):
        # The access key names the role and the token that fetched it, so a test
        # can tell which token GetRoleCredentials was called with.
        query = parse_qs(request.destination.query or "")
        role_name = query["role_name"][0]
        token = request.fields["x-amz-sso_bearer_token"].values[0]
        return 200, _JSON, _role_credentials_response(f"SSO.{role_name}.{token}")
    if host.startswith("oidc."):
        return 200, _JSON, _CREATE_TOKEN_RESPONSE
    if host.startswith("bedrock-runtime."):
        return 200, _JSON, b'{"asyncInvokeSummaries": []}'
    if host.startswith("sts."):
        form = parse_qs(body.decode())
        action = form["Action"][0]
        role_name = form["RoleArn"][0].rsplit("/", 1)[-1]
        return 200, [("content-type", "text/xml")], _sts_response(action, role_name)
    return 200, [("content-type", "application/xml")], _LIST_BUCKETS_RESPONSE


def _role_credentials_response(access_key_id: str) -> bytes:
    return json.dumps(
        {
            "roleCredentials": {
                "accessKeyId": access_key_id,
                "secretAccessKey": "SECRET",
                "sessionToken": "TOKEN",
                "expiration": 32472144000000,
            }
        }
    ).encode()


def _sts_response(action: str, role_name: str) -> bytes:
    return (
        f'<{action}Response xmlns="https://sts.amazonaws.com/doc/2011-06-15/">'
        f"<{action}Result><Credentials><AccessKeyId>{action}.{role_name}"
        "</AccessKeyId><SecretAccessKey>SECRET</SecretAccessKey>"
        "<SessionToken>TOKEN</SessionToken>"
        "<Expiration>2999-01-01T00:00:00Z</Expiration></Credentials>"
        f"</{action}Result></{action}Response>"
    ).encode()
