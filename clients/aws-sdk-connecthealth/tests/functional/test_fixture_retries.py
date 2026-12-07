# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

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

from ..integration import create_s3_client
from ..integration.conftest import _create_s3_bucket, _delete_s3_bucket

BUCKET_NAME = "integ-test-connecthealth-bucket-suffix"

Response = tuple[int, dict[str, str], str]


def _s3_error(status: int, code: str, message: str) -> Response:
    return (
        status,
        {"content-type": "application/xml"},
        f"<Error><Code>{code}</Code><Message>{message}</Message>"
        "<RequestId>req</RequestId></Error>",
    )


S3_SLOW_DOWN = _s3_error(503, "SlowDown", "Please reduce your request rate.")
S3_ACCESS_DENIED = _s3_error(403, "AccessDenied", "Access Denied")
S3_BUCKET_CREATED: Response = (200, {"location": f"/{BUCKET_NAME}"}, "")
S3_EMPTY_LISTING: Response = (
    200,
    {"content-type": "application/xml"},
    '<ListBucketResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/">'
    f"<Name>{BUCKET_NAME}</Name><KeyCount>0</KeyCount><MaxKeys>1000</MaxKeys>"
    "<IsTruncated>false</IsTruncated></ListBucketResult>",
)
S3_BUCKET_DELETED: Response = (204, {}, "")


class _Body:
    def __init__(self, body: bytes) -> None:
        self._body = body

    def stream(self, **kwargs: Any) -> Iterator[bytes]:
        yield self._body


@dataclass
class Wire:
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
    def __init__(self) -> None:
        self.waits: list[float] = []

    def __call__(self, delay: float) -> None:
        self.waits.append(delay)


@dataclass
class S3:
    client: Any
    sleep: FakeSleep

    def answer(self, wire: Wire) -> Wire:
        self.client.meta.events.register(f"before-send.s3.{wire.operation}", wire)
        return wire


@pytest.fixture
def s3(monkeypatch: pytest.MonkeyPatch) -> S3:
    monkeypatch.setenv("AWS_CONFIG_FILE", "/nonexistent")
    monkeypatch.setenv("AWS_SHARED_CREDENTIALS_FILE", "/nonexistent")
    monkeypatch.delenv("AWS_PROFILE", raising=False)
    monkeypatch.delenv("AWS_DEFAULT_PROFILE", raising=False)
    monkeypatch.setenv("AWS_RETRY_MODE", "legacy")
    monkeypatch.setenv("AWS_MAX_ATTEMPTS", "2")
    sleep = FakeSleep()
    monkeypatch.setattr(time, "sleep", sleep)
    monkeypatch.setattr(botocore.endpoint.Endpoint, "_send", _no_network)
    session = boto3.Session(
        aws_access_key_id="x", aws_secret_access_key="x", region_name="us-east-1"
    )
    result = S3(create_s3_client(session), sleep)
    assert result.client.meta.config.retries["mode"] != "adaptive"
    return result


def _expected_attempts(count: int, max_attempts: int) -> list[str]:
    return [f"attempt={n}; max={max_attempts}" for n in range(1, count + 1)]


def test_throttled_create_bucket_is_retried_until_it_succeeds(s3: S3) -> None:
    create = s3.answer(Wire("CreateBucket", [S3_SLOW_DOWN] * 6 + [S3_BUCKET_CREATED]))

    _create_s3_bucket(s3.client, BUCKET_NAME)

    assert create.attempt_headers() == _expected_attempts(7, 30)
    assert len(s3.sleep.waits) == 6
    for n, wait in enumerate(s3.sleep.waits):
        assert 0 <= wait <= 2**n


def test_create_bucket_throttled_29_times_succeeds_at_attempt_30(s3: S3) -> None:
    create = s3.answer(Wire("CreateBucket", [S3_SLOW_DOWN] * 29 + [S3_BUCKET_CREATED]))

    _create_s3_bucket(s3.client, BUCKET_NAME)

    assert create.attempt_headers() == _expected_attempts(30, 30)
    assert len(create.requests) == 30
    assert len(s3.sleep.waits) == 29


def test_throttled_list_objects_is_retried_until_the_bucket_is_deleted(s3: S3) -> None:
    listing = s3.answer(Wire("ListObjectsV2", [S3_SLOW_DOWN] * 3 + [S3_EMPTY_LISTING]))
    delete = s3.answer(Wire("DeleteBucket", [S3_BUCKET_DELETED]))

    _delete_s3_bucket(s3.client, BUCKET_NAME)

    assert listing.attempt_headers() == _expected_attempts(4, 30)
    assert delete.attempt_headers() == _expected_attempts(1, 30)


def test_throttle_that_never_ends_fails_after_30_attempts(s3: S3) -> None:
    create = s3.answer(Wire("CreateBucket", [S3_SLOW_DOWN]))

    with pytest.raises(ClientError) as caught:
        _create_s3_bucket(s3.client, BUCKET_NAME)

    assert caught.value.response.get("Error", {}).get("Code") == "SlowDown"
    assert "reached max retries: 29" in str(caught.value)
    assert create.attempt_headers() == _expected_attempts(30, 30)
    assert len(s3.sleep.waits) == 29


def test_other_error_is_raised_after_one_attempt(s3: S3) -> None:
    create = s3.answer(Wire("CreateBucket", [S3_ACCESS_DENIED]))

    with pytest.raises(ClientError) as caught:
        _create_s3_bucket(s3.client, BUCKET_NAME)

    assert caught.value.response.get("Error", {}).get("Code") == "AccessDenied"
    assert create.attempt_headers() == _expected_attempts(1, 30)
    assert s3.sleep.waits == []
