# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""The HealthScribe fixture's boto3 retries, against canned HTTP responses.

The botocore Stubber answers in ``before-call``, before the retry handler runs, so
these tests answer in ``before-send`` instead: each response then goes through
botocore's parser and its retry handler, as a response from the service does.
"""

import time
from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Any

import boto3
import botocore.endpoint
import pytest
from botocore.awsrequest import AWSPreparedRequest, AWSResponse
from botocore.compat import HTTPHeaders
from botocore.exceptions import ClientError

from ..integration import create_boto3_clients
from ..integration.conftest import _create_iam_role

ROLE_NAME = "integ-test-transcribe-streaming-role-suffix"
BUCKET_NAME = "integ-test-transcribe-streaming-bucket-suffix"
IAM_NS = "https://iam.amazonaws.com/doc/2010-05-08/"

# A status code, headers and a body.
Response = tuple[int, dict[str, str], str]


def _iam_error(status: int, code: str, message: str) -> Response:
    return (
        status,
        {"content-type": "text/xml"},
        f'<ErrorResponse xmlns="{IAM_NS}"><Error><Type>Sender</Type>'
        f"<Code>{code}</Code><Message>{message}</Message></Error>"
        "<RequestId>req</RequestId></ErrorResponse>",
    )


def _iam_success(operation: str, result: str = "") -> Response:
    return (
        200,
        {"content-type": "text/xml"},
        f'<{operation}Response xmlns="{IAM_NS}">{result}<ResponseMetadata>'
        f"<RequestId>req</RequestId></ResponseMetadata></{operation}Response>",
    )


IAM_THROTTLE = _iam_error(400, "Throttling", "Rate exceeded")
IAM_ACCESS_DENIED = _iam_error(403, "AccessDenied", "Not authorized")
IAM_ROLE_CREATED = _iam_success(
    "CreateRole",
    f"<CreateRoleResult><Role><Path>/</Path><RoleName>{ROLE_NAME}</RoleName>"
    f"<Arn>arn:aws:iam::123456789012:role/{ROLE_NAME}</Arn></Role></CreateRoleResult>",
)
IAM_POLICY_PUT = _iam_success("PutRolePolicy")


class _Body:
    def __init__(self, body: bytes) -> None:
        self._body = body

    def stream(self, **kwargs: Any) -> Iterator[bytes]:
        yield self._body


@dataclass
class Wire:
    """Answers each request of one operation from a list, and records the requests."""

    operation: str
    responses: list[Response]
    requests: list[AWSPreparedRequest] = field(default_factory=list[AWSPreparedRequest])

    def __call__(self, request: AWSPreparedRequest, **kwargs: Any) -> AWSResponse:
        response = self.responses[min(len(self.requests), len(self.responses) - 1)]
        self.requests.append(request)
        status, headers, body = response
        return AWSResponse(
            request.url, status, HTTPHeaders.from_dict(headers), _Body(body.encode())
        )

    def attempt_headers(self) -> list[str]:
        headers = [r.headers["amz-sdk-request"] for r in self.requests]
        return [h.decode() if isinstance(h, bytes) else h for h in headers]


def _no_network(self: Any, request: AWSPreparedRequest) -> AWSResponse:
    raise AssertionError(f"a request reached the network: {request.url}")


class FakeSleep:
    """Records botocore's retry waits instead of sleeping."""

    def __init__(self) -> None:
        self.waits: list[float] = []

    def __call__(self, delay: float) -> None:
        self.waits.append(delay)


@dataclass
class Clients:
    iam: Any
    s3: Any
    sts: Any
    sleep: FakeSleep

    def answer(self, client: Any, wire: Wire) -> Wire:
        service_id = client.meta.service_model.service_id.hyphenize()
        client.meta.events.register(f"before-send.{service_id}.{wire.operation}", wire)
        return wire


@pytest.fixture
def clients(monkeypatch: pytest.MonkeyPatch) -> Clients:
    """The fixture's clients, with a shell that asks for other retry settings."""
    monkeypatch.setenv("AWS_CONFIG_FILE", "/nonexistent")
    monkeypatch.setenv("AWS_SHARED_CREDENTIALS_FILE", "/nonexistent")
    monkeypatch.delenv("AWS_PROFILE", raising=False)
    monkeypatch.delenv("AWS_DEFAULT_PROFILE", raising=False)
    # Settings that differ from the fixture's, which must win over them.
    monkeypatch.setenv("AWS_RETRY_MODE", "legacy")
    monkeypatch.setenv("AWS_MAX_ATTEMPTS", "2")
    sleep = FakeSleep()
    monkeypatch.setattr(time, "sleep", sleep)
    # A request that no Wire answers fails the test instead of reaching AWS.
    monkeypatch.setattr(botocore.endpoint.Endpoint, "_send", _no_network)
    session = boto3.Session(
        aws_access_key_id="x", aws_secret_access_key="x", region_name="us-east-1"
    )
    result = Clients(*create_boto3_clients(session), sleep)
    for client in (result.iam, result.s3, result.sts):
        # FakeSleep replaces the retry waits only; the adaptive mode's rate limiter
        # waits on its own clock, so these tests would wait in real time.
        assert client.meta.config.retries["mode"] != "adaptive"
    return result


def _expected_attempts(count: int, max_attempts: int) -> list[str]:
    return [f"attempt={n}; max={max_attempts}" for n in range(1, count + 1)]


def test_throttled_put_role_policy_is_retried_until_it_succeeds(
    clients: Clients,
) -> None:
    """Six IAM throttles at PutRolePolicy and then a success create the role."""
    role = clients.answer(clients.iam, Wire("CreateRole", [IAM_ROLE_CREATED]))
    policy = clients.answer(
        clients.iam, Wire("PutRolePolicy", [IAM_THROTTLE] * 6 + [IAM_POLICY_PUT])
    )

    _create_iam_role(clients.iam, ROLE_NAME, BUCKET_NAME)

    assert len(role.requests) == 1
    assert policy.attempt_headers() == _expected_attempts(7, 30)
    # Each wait is full jitter on the throttle backoff: 1 s, doubled each time.
    assert len(clients.sleep.waits) == 6
    for n, wait in enumerate(clients.sleep.waits):
        assert 0 <= wait <= 2**n


def test_put_role_policy_throttled_29_times_succeeds_at_attempt_30(
    clients: Clients,
) -> None:
    """29 IAM throttles at PutRolePolicy and then a success create the role."""
    clients.answer(clients.iam, Wire("CreateRole", [IAM_ROLE_CREATED]))
    policy = clients.answer(
        clients.iam, Wire("PutRolePolicy", [IAM_THROTTLE] * 29 + [IAM_POLICY_PUT])
    )

    _create_iam_role(clients.iam, ROLE_NAME, BUCKET_NAME)

    assert policy.attempt_headers() == _expected_attempts(30, 30)
    assert len(policy.requests) == 30
    assert len(clients.sleep.waits) == 29


def test_throttle_that_never_ends_fails_after_30_attempts(clients: Clients) -> None:
    """A PutRolePolicy that is throttled at every attempt raises after 30 of them."""
    clients.answer(clients.iam, Wire("CreateRole", [IAM_ROLE_CREATED]))
    policy = clients.answer(clients.iam, Wire("PutRolePolicy", [IAM_THROTTLE]))

    with pytest.raises(ClientError) as caught:
        _create_iam_role(clients.iam, ROLE_NAME, BUCKET_NAME)

    assert caught.value.response.get("Error", {}).get("Code") == "Throttling"
    assert "reached max retries: 29" in str(caught.value)
    assert policy.attempt_headers() == _expected_attempts(30, 30)
    # Without an x-amz-retry-after header, botocore caps each wait at 20 s, so the 29
    # waits add up to 511 s or less.
    assert len(clients.sleep.waits) == 29
    assert all(wait <= 20 for wait in clients.sleep.waits)
    assert sum(clients.sleep.waits) <= 511


def test_other_error_is_raised_after_one_attempt(clients: Clients) -> None:
    """An AccessDenied at PutRolePolicy is not retried, and it fails the setup."""
    clients.answer(clients.iam, Wire("CreateRole", [IAM_ROLE_CREATED]))
    policy = clients.answer(clients.iam, Wire("PutRolePolicy", [IAM_ACCESS_DENIED]))

    with pytest.raises(ClientError) as caught:
        _create_iam_role(clients.iam, ROLE_NAME, BUCKET_NAME)

    assert caught.value.response.get("Error", {}).get("Code") == "AccessDenied"
    assert policy.attempt_headers() == _expected_attempts(1, 30)
    assert clients.sleep.waits == []


def test_s3_client_has_the_same_retries(clients: Clients) -> None:
    """An S3 SlowDown at PutBucketTagging, the fixture's tag call, gets 30 attempts."""
    slow_down: Response = (
        503,
        {"content-type": "application/xml"},
        "<Error><Code>SlowDown</Code><Message>Please reduce your request rate."
        "</Message><RequestId>req</RequestId></Error>",
    )
    tagging = clients.answer(clients.s3, Wire("PutBucketTagging", [slow_down]))

    with pytest.raises(ClientError) as caught:
        clients.s3.put_bucket_tagging(
            Bucket=BUCKET_NAME,
            Tagging={"TagSet": [{"Key": "Purpose", "Value": "IntegTest"}]},
        )

    assert caught.value.response.get("Error", {}).get("Code") == "SlowDown"
    assert tagging.attempt_headers() == _expected_attempts(30, 30)


def test_sts_client_has_the_same_retries(clients: Clients) -> None:
    """GetCallerIdentity, the fixture's first call, gets the same 30 attempts."""
    throttle: Response = (
        400,
        {"content-type": "text/xml"},
        '<ErrorResponse xmlns="https://sts.amazonaws.com/doc/2011-06-15/"><Error>'
        "<Type>Sender</Type><Code>Throttling</Code><Message>Rate exceeded</Message>"
        "</Error><RequestId>req</RequestId></ErrorResponse>",
    )
    identity = clients.answer(clients.sts, Wire("GetCallerIdentity", [throttle]))

    with pytest.raises(ClientError):
        clients.sts.get_caller_identity()

    assert identity.attempt_headers() == _expected_attempts(30, 30)
