# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

# pyright: reportPrivateUsage=false
import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from typing import Any
from unittest.mock import Mock, patch

import pytest
from aws_credentials_imds._imds import _IMDSRequestError
from aws_credentials_imds.client import IMDSConfig
from aws_credentials_imds.resolvers import IMDSCredentialsResolver
from smithy_core.exceptions import SmithyIdentityError
from smithy_http import Fields, HTTPRequest

ISO8601 = "%Y-%m-%dT%H:%M:%SZ"

_CREDS = {
    "AccessKeyId": "test-access-key",
    "SecretAccessKey": "test-secret-key",
    "Token": "test-session-token",
    "AccountId": "test-account",
    "Expiration": "2025-03-13T07:28:47Z",
}


def test_resolver_success() -> None:
    http_client = Mock()
    config = IMDSConfig()
    imds_client = Mock()
    resolver = IMDSCredentialsResolver(http_client, config)
    resolver._imds_client = imds_client

    imds_client.get.side_effect = ["test-profile", json.dumps(_CREDS)]

    credentials = resolver.get_identity(properties={})
    assert credentials.access_key_id == "test-access-key"
    assert credentials.secret_access_key == "test-secret-key"
    assert credentials.session_token == "test-session-token"
    assert credentials.account_id == "test-account"
    assert credentials.expiration == datetime(2025, 3, 13, 7, 28, 47, tzinfo=UTC)
    imds_client.get.assert_called()


def test_resolver_discovers_profile_with_trailing_slash() -> None:
    http_client = Mock()
    config = IMDSConfig()
    imds_client = Mock()
    resolver = IMDSCredentialsResolver(http_client, config)
    resolver._imds_client = imds_client

    imds_client.get.side_effect = ["test-profile", json.dumps(_CREDS)]

    resolver.get_identity(properties={})

    assert [call.kwargs["path"] for call in imds_client.get.call_args_list] == [
        "/latest/meta-data/iam/security-credentials/",
        "/latest/meta-data/iam/security-credentials/test-profile",
    ]


def test_resolver_uses_configured_profile_name() -> None:
    http_client = Mock()
    config = IMDSConfig(ec2_instance_profile_name="configured-profile")
    imds_client = Mock()
    resolver = IMDSCredentialsResolver(http_client, config)
    resolver._imds_client = imds_client

    imds_client.get.return_value = json.dumps(_CREDS)

    resolver.get_identity(properties={})

    # No profile lookup call when profile name is configured
    imds_client.get.assert_called_once_with(
        path="/latest/meta-data/iam/security-credentials/configured-profile",
        headers={"X-amzn-extended": "1"},
    )


def test_resolver_caches_credentials() -> None:
    http_client = Mock()
    config = IMDSConfig()
    imds_client = Mock()
    resolver = IMDSCredentialsResolver(http_client, config)
    resolver._imds_client = imds_client

    future = (datetime.now(UTC) + timedelta(minutes=10)).strftime(ISO8601)
    imds_client.get.side_effect = [
        "test-profile",
        json.dumps({**_CREDS, "Expiration": future}),
    ]

    first = resolver.get_identity(properties={})
    second = resolver.get_identity(properties={})

    assert first is second
    # Initial call for profile name, second call for credentials
    assert imds_client.get.call_count == 2


def test_resolver_refreshes_expired_credentials() -> None:
    http_client = Mock()
    config = IMDSConfig()
    imds_client = Mock()
    resolver = IMDSCredentialsResolver(http_client, config)
    resolver._imds_client = imds_client

    past = (datetime.now(UTC) - timedelta(minutes=10)).strftime(ISO8601)
    future = (datetime.now(UTC) + timedelta(minutes=10)).strftime(ISO8601)
    imds_client.get.side_effect = [
        "test-profile",
        json.dumps({**_CREDS, "AccessKeyId": "expired-key", "Expiration": past}),
        json.dumps({**_CREDS, "AccessKeyId": "fresh-key", "Expiration": future}),
    ]

    first = resolver.get_identity(properties={})
    second = resolver.get_identity(properties={})

    assert first is not second
    assert first.access_key_id == "expired-key"
    assert second.access_key_id == "fresh-key"
    # The refresh reuses the discovered profile name and skips discovery
    assert imds_client.get.call_count == 3


def test_resolver_requires_access_key_and_secret() -> None:
    http_client = Mock()
    config = IMDSConfig()
    imds_client = Mock()
    resolver = IMDSCredentialsResolver(http_client, config)
    resolver._imds_client = imds_client

    imds_client.get.side_effect = [
        "test-profile",
        json.dumps({"AccessKeyId": "test-access-key"}),
    ]

    with pytest.raises(
        SmithyIdentityError, match="AccessKeyId and SecretAccessKey are required"
    ):
        resolver.get_identity(properties={})


def _ok_responses(*bodies: bytes) -> list[Mock]:
    return [Mock(status=200, body=body, fields=Fields()) for body in bodies]


def test_resolver_owns_one_default_http_client() -> None:
    expired = {**_CREDS, "Expiration": "2000-01-01T00:00:00Z"}
    http_client = Mock()
    http_client.send.side_effect = _ok_responses(
        b"token",
        b"test-profile",
        json.dumps(expired).encode(),
        # No second token request: the token is reused across calls. No second
        # discovery either: the profile name is reused.
        json.dumps(_CREDS).encode(),
    )
    with patch(
        "aws_credentials_imds.resolvers.Urllib3HTTPClient", return_value=http_client
    ) as default_client:
        resolver = IMDSCredentialsResolver()
        resolver.get_identity(properties={})
        resolver.get_identity(properties={})

    default_client.assert_called_once()
    assert http_client.send.call_count == 4
    token_requests = [
        call
        for call in http_client.send.call_args_list
        if call.kwargs["request"].method == "PUT"
    ]
    assert len(token_requests) == 1


@pytest.mark.parametrize(
    ("config", "expected"), [(None, 1.0), (IMDSConfig(timeout=2.5), 2.5)]
)
def test_resolver_default_http_client_uses_config_timeout(
    config: IMDSConfig | None, expected: float
) -> None:
    with patch("aws_credentials_imds.resolvers.Urllib3HTTPClient") as default_client:
        IMDSCredentialsResolver(config=config)

    client_config = default_client.call_args.kwargs["client_config"]
    assert client_config.connect_timeout == expected
    assert client_config.read_timeout == expected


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
    from aws_credentials_imds._imds import _parse_identity

    credentials = _parse_identity({**_CREDS, "Expiration": expiration})

    assert credentials.expiration == datetime(2025, 3, 13, 7, 28, 47, tzinfo=UTC)


def test_resolver_shares_token_between_concurrent_threads() -> None:
    callers = 10
    # Hold the token request so every caller reaches the token cache before the
    # first token arrives.
    release = threading.Event()
    lock = threading.Lock()
    methods: list[str] = []

    def send(*, request: Any, request_config: Any) -> Mock:
        with lock:
            methods.append(request.method)
        if request.method == "PUT":
            release.wait(timeout=5)
            return Mock(status=200, body=b"token", fields=Fields())
        if request.destination.path.endswith("/test-profile"):
            return Mock(status=200, body=json.dumps(_CREDS).encode(), fields=Fields())
        return Mock(status=200, body=b"test-profile", fields=Fields())

    http_client = Mock()
    http_client.send.side_effect = send
    with patch(
        "aws_credentials_imds.resolvers.Urllib3HTTPClient", return_value=http_client
    ):
        resolver = IMDSCredentialsResolver()
        with ThreadPoolExecutor(callers) as pool:
            futures = [
                pool.submit(resolver.get_identity, properties={})
                for _ in range(callers)
            ]
            time.sleep(0.2)
            release.set()
            results = [future.result(timeout=5) for future in futures]

    assert all(r.access_key_id == "test-access-key" for r in results)
    assert methods.count("PUT") == 1


_LISTING = "/latest/meta-data/iam/security-credentials/"


def _not_found(profile: str) -> _IMDSRequestError:
    return _IMDSRequestError(
        f"IMDS returned 404 for path '{_LISTING}{profile}'.",
        status=404,
        is_retry_safe=False,
    )


def _expiring(access_key_id: str, minutes: int) -> str:
    expiration = (datetime.now(UTC) + timedelta(minutes=minutes)).strftime(ISO8601)
    return json.dumps(
        {**_CREDS, "AccessKeyId": access_key_id, "Expiration": expiration}
    )


def _paths(imds_client: Mock) -> list[str]:
    return [call.kwargs["path"] for call in imds_client.get.call_args_list]


def _resolver_with(*replies: Any, config: IMDSConfig | None = None):
    imds_client = Mock()
    imds_client.get.side_effect = list(replies)
    resolver = IMDSCredentialsResolver(Mock(), config or IMDSConfig())
    resolver._imds_client = imds_client
    return resolver, imds_client


def test_resolver_rediscovers_profile_name_after_not_found() -> None:
    resolver, imds_client = _resolver_with(
        "old-profile",
        _expiring("old-key", -10),
        _not_found("old-profile"),
        "new-profile",
        _expiring("new-key", -10),
        _expiring("newer-key", 10),
    )

    assert resolver.get_identity(properties={}).access_key_id == "old-key"
    assert resolver.get_identity(properties={}).access_key_id == "new-key"
    assert resolver.get_identity(properties={}).access_key_id == "newer-key"

    assert _paths(imds_client) == [
        _LISTING,
        f"{_LISTING}old-profile",
        f"{_LISTING}old-profile",
        _LISTING,
        f"{_LISTING}new-profile",
        f"{_LISTING}new-profile",
    ]


def test_resolver_rediscovers_profile_name_only_once_per_call() -> None:
    resolver, imds_client = _resolver_with(
        "old-profile",
        _expiring("old-key", -10),
        _not_found("old-profile"),
        "new-profile",
        _not_found("new-profile"),
    )
    resolver.get_identity(properties={})

    with pytest.raises(SmithyIdentityError, match="404"):
        resolver.get_identity(properties={})

    assert _paths(imds_client) == [
        _LISTING,
        f"{_LISTING}old-profile",
        f"{_LISTING}old-profile",
        _LISTING,
        f"{_LISTING}new-profile",
    ]


def test_resolver_keeps_profile_name_after_other_failures() -> None:
    resolver, imds_client = _resolver_with(
        "test-profile",
        _expiring("old-key", -10),
        SmithyIdentityError("IMDS request failed after 4 attempt(s)"),
        _expiring("new-key", 10),
    )
    resolver.get_identity(properties={})

    with pytest.raises(SmithyIdentityError, match="4 attempt"):
        resolver.get_identity(properties={})
    assert resolver.get_identity(properties={}).access_key_id == "new-key"

    assert _paths(imds_client) == [
        _LISTING,
        f"{_LISTING}test-profile",
        f"{_LISTING}test-profile",
        f"{_LISTING}test-profile",
    ]


def test_resolver_does_not_rediscover_configured_profile_name() -> None:
    resolver, imds_client = _resolver_with(
        _not_found("configured-profile"),
        config=IMDSConfig(ec2_instance_profile_name="configured-profile"),
    )

    with pytest.raises(SmithyIdentityError, match="404"):
        resolver.get_identity(properties={})

    assert _paths(imds_client) == [f"{_LISTING}configured-profile"]


def test_resolver_does_not_rediscover_after_not_found_on_first_lookup() -> None:
    resolver, imds_client = _resolver_with("test-profile", _not_found("test-profile"))

    with pytest.raises(SmithyIdentityError, match="404"):
        resolver.get_identity(properties={})

    assert _paths(imds_client) == [_LISTING, f"{_LISTING}test-profile"]
    assert resolver._profile_name is None


def test_resolver_does_not_store_configured_profile_name() -> None:
    resolver, _ = _resolver_with(
        _expiring("test-key", 10),
        config=IMDSConfig(ec2_instance_profile_name="configured-profile"),
    )

    resolver.get_identity(properties={})

    assert resolver._profile_name is None


@pytest.mark.parametrize("listing", ["test-profile\n", " test-profile "])
def test_resolver_strips_whitespace_from_profile_listing(listing: str) -> None:
    resolver, imds_client = _resolver_with(listing, json.dumps(_CREDS))

    resolver.get_identity(properties={})

    assert _paths(imds_client) == [_LISTING, f"{_LISTING}test-profile"]


_EXTENDED_HEADER = "X-amzn-extended"


def _resolver_over_http(
    *bodies: str, config: IMDSConfig | None = None
) -> tuple[IMDSCredentialsResolver, Mock]:
    """Return a resolver whose real IMDS client sends through a mock HTTP client.

    The first reply answers the token request, and ``bodies`` answer the metadata
    requests in order.
    """
    http_client = Mock()
    http_client.send.side_effect = _ok_responses(
        b"token", *(body.encode() for body in bodies)
    )
    return IMDSCredentialsResolver(http_client, config or IMDSConfig()), http_client


def _sent(http_client: Mock) -> list[HTTPRequest]:
    return [call.kwargs["request"] for call in http_client.send.call_args_list]


def test_resolver_sends_extended_header_only_on_credentials_get() -> None:
    resolver, http_client = _resolver_over_http("test-profile", json.dumps(_CREDS))

    resolver.get_identity(properties={})

    token_put, listing_get, credentials_get = _sent(http_client)
    assert token_put.method == "PUT"
    assert listing_get.destination.path == _LISTING
    assert credentials_get.destination.path == f"{_LISTING}test-profile"
    assert _EXTENDED_HEADER not in token_put.fields
    assert _EXTENDED_HEADER not in listing_get.fields
    assert credentials_get.fields[_EXTENDED_HEADER].values == ["1"]


# An IMDS credentials document that includes AccountId. Its expiration has passed,
# so each resolution fetches again instead of returning cached credentials.
_EXTENDED_CREDENTIALS = {
    "Code": "Success",
    "LastUpdated": "2026-08-19T18:00:00Z",
    "Type": "AWS-HMAC",
    "AccessKeyId": "ASIAIOSFODNN7EXAMPLE",
    "SecretAccessKey": "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
    "Token": "AQoEXAMPLEH4aoAH0gNCAPyJxz4BlCFFxWNE1OPTgk5TthT+FvwqnKw...(truncated)",
    "Expiration": "2026-08-19T19:00:00Z",
}


def test_resolver_returns_credentials_with_account_id() -> None:
    """Credentials include the account ID that IMDS returns."""
    document = json.dumps(
        {
            **_EXTENDED_CREDENTIALS,
            "UnexpectedElement1": {"Name": "ignore-me-1"},
            "AccountId": "123456789012",
        }
    )
    resolver, http_client = _resolver_over_http("my-profile-0001", document, document)

    outcomes = [resolver.get_identity(properties={}) for _ in range(2)]

    assert [c.account_id for c in outcomes] == ["123456789012", "123456789012"]
    gets = [r for r in _sent(http_client) if r.method == "GET"]
    assert [r.destination.path for r in gets] == [
        _LISTING,
        f"{_LISTING}my-profile-0001",
        f"{_LISTING}my-profile-0001",
    ]
    for credentials_get in gets[1:]:
        assert credentials_get.fields[_EXTENDED_HEADER].values == ["1"]


def test_resolver_returns_credentials_when_account_id_is_unavailable() -> None:
    """Credentials resolve without an account ID when IMDS omits it."""
    document = json.dumps(
        {**_EXTENDED_CREDENTIALS, "UnexpectedElement4": {"Name": "ignore-me-4"}}
    )
    resolver, http_client = _resolver_over_http("my-profile-0004", document, document)

    outcomes = [resolver.get_identity(properties={}) for _ in range(2)]

    for credentials in outcomes:
        assert credentials.access_key_id == "ASIAIOSFODNN7EXAMPLE"
        assert credentials.account_id is None
    gets = [r for r in _sent(http_client) if r.method == "GET"]
    assert [r.destination.path for r in gets] == [
        _LISTING,
        f"{_LISTING}my-profile-0004",
        f"{_LISTING}my-profile-0004",
    ]
    for credentials_get in gets[1:]:
        assert credentials_get.fields[_EXTENDED_HEADER].values == ["1"]
