# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
import json
import os
import traceback
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import Mock, patch

import pytest
from aws_credentials_http import ContainerCredentialsResolver
from smithy_aws_core.identity import AWSCredentialsIdentity
from smithy_core import URI
from smithy_core.exceptions import SmithyIdentityError

DEFAULT_RESPONSE_DATA = {
    "AccessKeyId": "akid123",
    "SecretAccessKey": "s3cr3t",
    "Token": "session_token",
}
ISO8601 = "%Y-%m-%dT%H:%M:%SZ"


def mock_http_client_response(status: int, body: bytes) -> Mock:
    http_client = Mock()
    response = Mock()
    response.status = status
    response.body = body
    http_client.send.return_value = response
    return http_client


def _assert_expected_identity(identity: AWSCredentialsIdentity) -> None:
    assert identity.access_key_id == DEFAULT_RESPONSE_DATA["AccessKeyId"]
    assert identity.secret_access_key == DEFAULT_RESPONSE_DATA["SecretAccessKey"]
    assert identity.session_token == DEFAULT_RESPONSE_DATA["Token"]


def test_resolver_env_relative() -> None:
    response_body = json.dumps(DEFAULT_RESPONSE_DATA)
    http_client = mock_http_client_response(200, response_body.encode())

    with patch.dict(
        os.environ, {ContainerCredentialsResolver.ENV_VAR: "/test"}, clear=True
    ):
        resolver = ContainerCredentialsResolver(http_client)
        identity = resolver.get_identity(properties={})

    expected_url = URI(
        scheme="http",
        host="169.254.170.2",
        path="/test",
    )
    http_request = http_client.send.call_args_list[0].args[0]
    assert http_request.destination == expected_url
    _assert_expected_identity(identity)


def test_resolver_env_full() -> None:
    response_body = json.dumps(DEFAULT_RESPONSE_DATA)
    http_client = mock_http_client_response(200, response_body.encode())

    with patch.dict(
        os.environ,
        {ContainerCredentialsResolver.ENV_VAR_FULL: "http://169.254.170.23/full"},
        clear=True,
    ):
        resolver = ContainerCredentialsResolver(http_client)
        identity = resolver.get_identity(properties={})

    expected_url = URI(
        scheme="http",
        host="169.254.170.23",
        path="/full",
    )
    http_request = http_client.send.call_args_list[0].args[0]
    assert http_request.destination == expected_url
    assert http_request.destination.query is None
    _assert_expected_identity(identity)


def test_resolver_env_full_with_query() -> None:
    response_body = json.dumps(DEFAULT_RESPONSE_DATA)
    http_client = mock_http_client_response(200, response_body.encode())

    with patch.dict(
        os.environ,
        {
            ContainerCredentialsResolver.ENV_VAR_FULL: (
                "http://169.254.170.23/full?role=task%2Fworker&version=1"
            )
        },
        clear=True,
    ):
        resolver = ContainerCredentialsResolver(http_client)
        identity = resolver.get_identity(properties={})

    expected_url = URI(
        scheme="http",
        host="169.254.170.23",
        path="/full",
        query="role=task%2Fworker&version=1",
    )
    http_request = http_client.send.call_args_list[0].args[0]
    assert http_request.destination == expected_url
    assert http_request.destination.query == "role=task%2Fworker&version=1"
    _assert_expected_identity(identity)


def test_resolver_env_token() -> None:
    response_body = json.dumps(DEFAULT_RESPONSE_DATA)
    http_client = mock_http_client_response(200, response_body.encode())

    with patch.dict(
        os.environ,
        {
            ContainerCredentialsResolver.ENV_VAR_FULL: ("http://169.254.170.23/full"),
            ContainerCredentialsResolver.ENV_VAR_AUTH_TOKEN: "Bearer foobar",
        },
        clear=True,
    ):
        resolver = ContainerCredentialsResolver(http_client)
        identity = resolver.get_identity(properties={})

    expected_url = URI(
        scheme="http",
        host="169.254.170.23",
        path="/full",
    )
    http_request = http_client.send.call_args_list[0].args[0]
    assert http_request.destination == expected_url
    assert "Authorization" in http_request.fields
    auth_field = http_request.fields.get("Authorization")
    assert auth_field is not None
    assert auth_field.as_string() == "Bearer foobar"
    _assert_expected_identity(identity)


def test_resolver_env_token_file(tmp_path: Path) -> None:
    response_body = json.dumps(DEFAULT_RESPONSE_DATA)
    http_client = mock_http_client_response(200, response_body.encode())
    token_file = tmp_path / "token_file"
    token_file.write_text("Bearer barfoo")

    with patch.dict(
        os.environ,
        {
            ContainerCredentialsResolver.ENV_VAR_FULL: ("http://169.254.170.23/full"),
            ContainerCredentialsResolver.ENV_VAR_AUTH_TOKEN_FILE: str(token_file),
        },
        clear=True,
    ):
        resolver = ContainerCredentialsResolver(http_client)
        identity = resolver.get_identity(properties={})

    expected_url = URI(
        scheme="http",
        host="169.254.170.23",
        path="/full",
    )
    http_request = http_client.send.call_args_list[0].args[0]
    assert http_request.destination == expected_url
    assert "Authorization" in http_request.fields
    auth_field = http_request.fields.get("Authorization")
    assert auth_field is not None
    assert auth_field.as_string() == "Bearer barfoo"
    _assert_expected_identity(identity)


def test_resolver_env_token_file_invalid_bytes(tmp_path: Path) -> None:
    response_body = json.dumps(DEFAULT_RESPONSE_DATA)
    http_client = mock_http_client_response(200, response_body.encode())
    token_file = tmp_path / "token_file"
    token_file.write_bytes(b"Bearer bar\xff\xfe\xfafoo")

    with patch.dict(
        os.environ,
        {
            ContainerCredentialsResolver.ENV_VAR_FULL: ("http://169.254.170.23/full"),
            ContainerCredentialsResolver.ENV_VAR_AUTH_TOKEN_FILE: str(token_file),
        },
        clear=True,
    ):
        resolver = ContainerCredentialsResolver(http_client)
        with pytest.raises(
            SmithyIdentityError, match="Unable to read valid utf-8 bytes from "
        ):
            resolver.get_identity(properties={})


def test_resolver_env_token_file_precedence(tmp_path: Path) -> None:
    response_body = json.dumps(DEFAULT_RESPONSE_DATA)
    http_client = mock_http_client_response(200, response_body.encode())
    token_file = tmp_path / "token_file"
    token_file.write_text("Bearer barfoo")

    with patch.dict(
        os.environ,
        {
            ContainerCredentialsResolver.ENV_VAR_FULL: ("http://169.254.170.23/full"),
            ContainerCredentialsResolver.ENV_VAR_AUTH_TOKEN_FILE: str(token_file),
            ContainerCredentialsResolver.ENV_VAR_AUTH_TOKEN: "Bearer foobar",
        },
        clear=True,
    ):
        resolver = ContainerCredentialsResolver(http_client)
        identity = resolver.get_identity(properties={})

    expected_url = URI(
        scheme="http",
        host="169.254.170.23",
        path="/full",
    )
    http_request = http_client.send.call_args_list[0].args[0]
    assert http_request.destination == expected_url
    assert "Authorization" in http_request.fields
    auth_field = http_request.fields.get("Authorization")
    assert auth_field is not None
    assert auth_field.as_string() == "Bearer barfoo"
    _assert_expected_identity(identity)


@pytest.mark.parametrize("token", ["Bearer foo\r\nInjected: bar", "Bearer foo\nbar"])
def test_resolver_env_token_rejects_crlf(token: str) -> None:
    response_body = json.dumps(DEFAULT_RESPONSE_DATA)
    http_client = mock_http_client_response(200, response_body.encode())

    with patch.dict(
        os.environ,
        {
            ContainerCredentialsResolver.ENV_VAR_FULL: ("http://169.254.170.23/full"),
            ContainerCredentialsResolver.ENV_VAR_AUTH_TOKEN: token,
        },
        clear=True,
    ):
        resolver = ContainerCredentialsResolver(http_client)
        with pytest.raises(
            SmithyIdentityError, match="Auth token value is not a legal header value"
        ):
            resolver.get_identity(properties={})

    http_client.send.assert_not_called()


def test_resolver_env_token_file_rejects_crlf(tmp_path: Path) -> None:
    response_body = json.dumps(DEFAULT_RESPONSE_DATA)
    http_client = mock_http_client_response(200, response_body.encode())
    token_file = tmp_path / "token_file"
    token_file.write_text("Bearer foo\r\nInjected: bar")

    with patch.dict(
        os.environ,
        {
            ContainerCredentialsResolver.ENV_VAR_FULL: ("http://169.254.170.23/full"),
            ContainerCredentialsResolver.ENV_VAR_AUTH_TOKEN_FILE: str(token_file),
        },
        clear=True,
    ):
        resolver = ContainerCredentialsResolver(http_client)
        with pytest.raises(
            SmithyIdentityError, match="Auth token value is not a legal header value"
        ):
            resolver.get_identity(properties={})

    http_client.send.assert_not_called()


def test_resolver_valid_credentials_reused() -> None:
    response_data = dict(DEFAULT_RESPONSE_DATA)
    expiration = datetime.now(UTC) + timedelta(minutes=10)
    response_data["Expiration"] = expiration.strftime(ISO8601)
    http_client = mock_http_client_response(200, json.dumps(response_data).encode())

    with patch.dict(
        os.environ, {ContainerCredentialsResolver.ENV_VAR: "/test"}, clear=True
    ):
        resolver = ContainerCredentialsResolver(http_client)
        identity_one = resolver.get_identity(properties={})
        identity_two = resolver.get_identity(properties={})

    _assert_expected_identity(identity_one)
    assert identity_one is identity_two


def test_resolver_expired_credentials_refreshed() -> None:
    response_data = dict(DEFAULT_RESPONSE_DATA)
    expiration = datetime.now(UTC) - timedelta(minutes=10)
    response_data["Expiration"] = expiration.strftime(ISO8601)
    http_client = mock_http_client_response(200, json.dumps(response_data).encode())

    with patch.dict(
        os.environ, {ContainerCredentialsResolver.ENV_VAR: "/test"}, clear=True
    ):
        resolver = ContainerCredentialsResolver(http_client)
        identity_one = resolver.get_identity(properties={})
        identity_two = resolver.get_identity(properties={})

    _assert_expected_identity(identity_one)
    assert identity_one.access_key_id == identity_two.access_key_id
    assert identity_one.secret_access_key == identity_two.secret_access_key
    assert identity_one.session_token == identity_two.session_token
    assert identity_one is not identity_two


def test_resolver_missing_env() -> None:
    response_body = json.dumps(DEFAULT_RESPONSE_DATA)
    http_client = mock_http_client_response(200, response_body.encode())

    with patch.dict(os.environ, {}, clear=True):
        resolver = ContainerCredentialsResolver(http_client)
        with pytest.raises(SmithyIdentityError):
            resolver.get_identity(properties={})


def test_resolver_closes_default_http_client() -> None:
    http_client = mock_http_client_response(
        200, json.dumps(DEFAULT_RESPONSE_DATA).encode()
    )
    with (
        patch.dict(
            os.environ, {ContainerCredentialsResolver.ENV_VAR: "/test"}, clear=True
        ),
        patch("aws_credentials_http.resolvers.Urllib3HTTPClient") as default_client,
    ):
        default_client.return_value.__enter__.return_value = http_client
        identity = ContainerCredentialsResolver().get_identity(properties={})

    _assert_expected_identity(identity)
    default_client.return_value.__exit__.assert_called_once()


@pytest.mark.parametrize(
    "expiration",
    [
        "2025-03-13T07:28:47Z",
        "2025-03-13T07:28:47+00:00",
        "2025-03-13T12:28:47+05:00",
        "2025-03-12T23:28:47-08:00",
        "2025-03-13T07:28:47",
    ],
)
def test_expiration_offset_is_converted_to_utc(expiration: str) -> None:
    from aws_credentials_http._container import (
        _parse_identity,  # pyright: ignore[reportPrivateUsage]
    )

    credentials = _parse_identity({**DEFAULT_RESPONSE_DATA, "Expiration": expiration})

    assert credentials.expiration == datetime(2025, 3, 13, 7, 28, 47, tzinfo=UTC)


def test_resolver_env_token_file_is_directory(tmp_path: Path) -> None:
    http_client = mock_http_client_response(
        200, json.dumps(DEFAULT_RESPONSE_DATA).encode()
    )

    with patch.dict(
        os.environ,
        {
            ContainerCredentialsResolver.ENV_VAR_FULL: "http://169.254.170.23/full",
            ContainerCredentialsResolver.ENV_VAR_AUTH_TOKEN_FILE: str(tmp_path),
        },
        clear=True,
    ):
        resolver = ContainerCredentialsResolver(http_client)
        with pytest.raises(
            SmithyIdentityError,
            match="Unable to read AWS_CONTAINER_AUTHORIZATION_TOKEN_FILE file",
        ):
            resolver.get_identity(properties={})

    http_client.send.assert_not_called()


@pytest.mark.parametrize(
    "full_uri",
    [
        "http://127.0.0.1:99999/full",
        "http://127.0.0.1:abc/full",
        "http://[::1/full",
    ],
)
def test_resolver_env_full_invalid_port(full_uri: str) -> None:
    http_client = mock_http_client_response(
        200, json.dumps(DEFAULT_RESPONSE_DATA).encode()
    )

    with patch.dict(
        os.environ, {ContainerCredentialsResolver.ENV_VAR_FULL: full_uri}, clear=True
    ):
        resolver = ContainerCredentialsResolver(http_client)
        with pytest.raises(
            SmithyIdentityError, match="AWS_CONTAINER_CREDENTIALS_FULL_URI is invalid"
        ):
            resolver.get_identity(properties={})

    http_client.send.assert_not_called()


@pytest.mark.parametrize(
    ("body", "match"),
    [
        (b"[]", "must be a JSON object, got list"),
        (b"null", "must be a JSON object, got NoneType"),
        (b'"credentials"', "must be a JSON object, got str"),
        (
            json.dumps({**DEFAULT_RESPONSE_DATA, "Expiration": "tomorrow"}).encode(),
            "Expiration that is not an ISO 8601 timestamp",
        ),
    ],
)
def test_resolver_invalid_credentials_document(body: bytes, match: str) -> None:
    http_client = mock_http_client_response(200, body)

    with patch.dict(
        os.environ, {ContainerCredentialsResolver.ENV_VAR: "/test"}, clear=True
    ):
        resolver = ContainerCredentialsResolver(http_client)
        with pytest.raises(SmithyIdentityError, match=match):
            resolver.get_identity(properties={})

    # The response was received, so a malformed document is not retried.
    assert http_client.send.call_count == 1


_SECRET_ACCESS_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
_CREDENTIALS_BODY = json.dumps(
    {**DEFAULT_RESPONSE_DATA, "SecretAccessKey": _SECRET_ACCESS_KEY}
).encode()


@pytest.mark.parametrize(
    ("status", "body"),
    [
        (200, _CREDENTIALS_BODY[:-10]),
        (200, _CREDENTIALS_BODY + b"}"),
        (500, _CREDENTIALS_BODY),
        (200, b"\xff\xfe" + _CREDENTIALS_BODY),
    ],
)
def test_resolver_error_omits_response_body(status: int, body: bytes) -> None:
    http_client = mock_http_client_response(status, body)

    with (
        patch.dict(
            os.environ, {ContainerCredentialsResolver.ENV_VAR: "/test"}, clear=True
        ),
        patch("aws_credentials_http._container._SLEEP_SECONDS", 0),
    ):
        resolver = ContainerCredentialsResolver(http_client)
        with pytest.raises(SmithyIdentityError) as error:
            resolver.get_identity(properties={})

    assert _SECRET_ACCESS_KEY not in "".join(traceback.format_exception(error.value))


def test_resolver_parse_error_suppresses_chained_decode_error() -> None:
    # JSONDecodeError keeps the whole body in its ``doc`` attribute.
    http_client = mock_http_client_response(200, _CREDENTIALS_BODY[:-10])

    with (
        patch.dict(
            os.environ, {ContainerCredentialsResolver.ENV_VAR: "/test"}, clear=True
        ),
        patch("aws_credentials_http._container._SLEEP_SECONDS", 0),
    ):
        resolver = ContainerCredentialsResolver(http_client)
        with pytest.raises(SmithyIdentityError) as error:
            resolver.get_identity(properties={})

    parse_error = error.value.__cause__
    assert isinstance(parse_error, SmithyIdentityError)
    assert parse_error.__cause__ is None
    assert parse_error.__suppress_context__
