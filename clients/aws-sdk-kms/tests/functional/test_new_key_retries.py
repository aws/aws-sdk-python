# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""The integration tests' wait for a new key, against KMS wire responses."""

import base64
import json
import time
from collections.abc import AsyncIterator
from contextlib import AsyncExitStack
from types import SimpleNamespace
from typing import cast

import pytest
from aws_sdk_kms.aio.client import AsyncKMSClient
from aws_sdk_kms.aio.config import AsyncKMSConfig
from aws_sdk_kms.client import KMSClient
from aws_sdk_kms.config import KMSConfig
from aws_sdk_kms.models import (
    DecryptInput,
    EncryptInput,
    InvalidCiphertextException,
    NotFoundException,
)
from dual_mode import MODES, AwaitableClient, Mode
from smithy_core.exceptions import CallError
from smithy_test import HTTPMockController, mock
from smithy_test.aio import mock_async

from .. import integration
from ..integration import retry_while_key_propagates
from ..integration import test_keys as keys

JSON_HEADERS = {"content-type": "application/x-amz-json-1.1"}
KEY_ID = "1234abcd-12ab-34cd-56ef-1234567890ab"
KEY_ARN = f"arn:aws:kms:us-west-2:111122223333:key/{KEY_ID}"
PLAINTEXT = bytes(range(256)) * 2
CIPHERTEXT = b"ciphertext-blob"


def _b64(data: bytes) -> str:
    return base64.b64encode(data).decode()


def _error(code: str, message: str) -> str:
    return json.dumps({"__type": code, "message": message})


NOT_FOUND = _error("NotFoundException", f"Key '{KEY_ARN}' does not exist")
THROTTLE = _error("ThrottlingException", "Rate exceeded")
INVALID_CIPHERTEXT = json.dumps({"__type": "InvalidCiphertextException"})
ENCRYPTED = json.dumps(
    {
        "CiphertextBlob": _b64(CIPHERTEXT),
        "KeyId": KEY_ARN,
        "EncryptionAlgorithm": "SYMMETRIC_DEFAULT",
    }
)
DECRYPTED = json.dumps(
    {
        "KeyId": KEY_ARN,
        "Plaintext": _b64(PLAINTEXT),
        "EncryptionAlgorithm": "SYMMETRIC_DEFAULT",
    }
)
ENCRYPT = {"x-amz-target": "TrentService.Encrypt"}
DECRYPT = {"x-amz-target": "TrentService.Decrypt"}


@pytest.fixture(autouse=True)
def no_waits(monkeypatch: pytest.MonkeyPatch) -> None:
    """Polls again at once, keeping the deadline that the live tests use."""
    monkeypatch.setattr(integration, "NEW_KEY_INTERVAL", 0.0)
    monkeypatch.setattr(keys, "os", SimpleNamespace(urandom=_known_bytes))


def _known_bytes(n: int) -> bytes:
    """Stands in for os.urandom, so a canned Decrypt response can match the plaintext."""
    return PLAINTEXT[:n]


class Mocked:
    def __init__(self, kms: AsyncKMSClient, controller: HTTPMockController) -> None:
        self.kms = kms
        self.controller = controller


@pytest.fixture(params=MODES)
async def mocked(request: pytest.FixtureRequest) -> AsyncIterator[Mocked]:
    """A KMS client in each mode whose requests the mock answers."""
    mode = cast(Mode, request.param)
    async with AsyncExitStack() as stack:
        if mode == "async":
            client = AsyncKMSClient(await AsyncKMSConfig.resolve(region="us-west-2"))
            controller = await mock_async(client)
            kms = await stack.enter_async_context(client)
        else:
            sync = KMSClient(KMSConfig.resolve(region="us-west-2"))
            controller = mock(sync)
            adapter = await stack.enter_async_context(AwaitableClient(sync))
            kms = cast(AsyncKMSClient, adapter)
        yield Mocked(kms, controller)


def _targets(controller: HTTPMockController) -> list[str]:
    return [
        value
        for request in controller.requests
        for field in request.fields
        if field.name.lower() == "x-amz-target"
        for value in field.values
    ]


async def test_round_trip_retries_an_encrypt_that_does_not_find_the_key(
    mocked: Mocked,
) -> None:
    """A NotFound 400 on the first Encrypt is retried, and the round trip still passes."""
    controller = mocked.controller
    controller.expect_request(headers=ENCRYPT).respond_with(
        400, JSON_HEADERS, NOT_FOUND
    )
    controller.expect_request(headers=ENCRYPT).respond_with(
        200, JSON_HEADERS, ENCRYPTED
    )
    controller.expect_request(headers=DECRYPT).respond_with(
        200, JSON_HEADERS, DECRYPTED
    )

    with controller:
        await keys.test_encrypt_decrypt_round_trips_binary_with_context(
            mocked.kms, KEY_ID
        )

    assert _targets(controller) == [
        "TrentService.Encrypt",
        "TrentService.Encrypt",
        "TrentService.Decrypt",
    ]


async def test_round_trip_retries_a_decrypt_that_does_not_find_the_key(
    mocked: Mocked,
) -> None:
    """A NotFound 400 on the Decrypt is retried too."""
    controller = mocked.controller
    controller.expect_request(headers=ENCRYPT).respond_with(
        200, JSON_HEADERS, ENCRYPTED
    )
    controller.expect_request(headers=DECRYPT).respond_with(
        400, JSON_HEADERS, NOT_FOUND
    )
    controller.expect_request(headers=DECRYPT).respond_with(
        200, JSON_HEADERS, DECRYPTED
    )

    with controller:
        await keys.test_encrypt_decrypt_round_trips_binary_with_context(
            mocked.kms, KEY_ID
        )

    assert _targets(controller) == [
        "TrentService.Encrypt",
        "TrentService.Decrypt",
        "TrentService.Decrypt",
    ]


async def test_round_trip_still_fails_on_a_wrong_plaintext(mocked: Mocked) -> None:
    """The retry does not weaken the round trip's check of the decrypted bytes."""
    controller = mocked.controller
    wrong = json.dumps({"KeyId": KEY_ARN, "Plaintext": _b64(b"other")})
    controller.expect_request(headers=ENCRYPT).respond_with(
        200, JSON_HEADERS, ENCRYPTED
    )
    controller.expect_request(headers=DECRYPT).respond_with(200, JSON_HEADERS, wrong)

    with pytest.raises(AssertionError):
        await keys.test_encrypt_decrypt_round_trips_binary_with_context(
            mocked.kms, KEY_ID
        )


async def test_wrong_context_test_retries_not_found_and_keeps_its_error_class(
    mocked: Mocked,
) -> None:
    """NotFound on Encrypt and on Decrypt is retried; InvalidCiphertext is raised to the test."""
    controller = mocked.controller
    controller.expect_request(headers=ENCRYPT).respond_with(
        400, JSON_HEADERS, NOT_FOUND
    )
    controller.expect_request(headers=ENCRYPT).respond_with(
        200, JSON_HEADERS, ENCRYPTED
    )
    controller.expect_request(headers=DECRYPT).respond_with(
        400, JSON_HEADERS, NOT_FOUND
    )
    controller.expect_request(headers=DECRYPT).respond_with(
        400, JSON_HEADERS, INVALID_CIPHERTEXT
    )

    with controller:
        await keys.test_decrypt_with_wrong_encryption_context_is_rejected(
            mocked.kms, KEY_ID
        )

    assert _targets(controller) == [
        "TrentService.Encrypt",
        "TrentService.Encrypt",
        "TrentService.Decrypt",
        "TrentService.Decrypt",
    ]


async def test_wrong_context_test_fails_when_decrypt_succeeds(mocked: Mocked) -> None:
    """The negative test still fails if KMS accepts the wrong encryption context."""
    controller = mocked.controller
    controller.expect_request(headers=ENCRYPT).respond_with(
        200, JSON_HEADERS, ENCRYPTED
    )
    controller.expect_request(headers=DECRYPT).respond_with(
        200, JSON_HEADERS, DECRYPTED
    )

    with pytest.raises(pytest.fail.Exception):
        await keys.test_decrypt_with_wrong_encryption_context_is_rejected(
            mocked.kms, KEY_ID
        )


async def test_does_not_retry_invalid_ciphertext(mocked: Mocked) -> None:
    """An InvalidCiphertext 400 is raised after 1 request."""
    controller = mocked.controller
    controller.expect_request(headers=DECRYPT).respond_with(
        400, JSON_HEADERS, INVALID_CIPHERTEXT
    )
    kms = mocked.kms

    with pytest.raises(InvalidCiphertextException):
        await retry_while_key_propagates(
            lambda: kms.decrypt(DecryptInput(ciphertext_blob=CIPHERTEXT))
        )

    assert len(controller.requests) == 1


async def test_does_not_retry_a_throttle(mocked: Mocked) -> None:
    """A ThrottlingException 400, which the KMS model does not name, is raised after 1 request."""
    controller = mocked.controller
    controller.expect_request(headers=ENCRYPT).respond_with(400, JSON_HEADERS, THROTTLE)
    kms = mocked.kms

    with pytest.raises(CallError) as caught:
        await retry_while_key_propagates(
            lambda: kms.encrypt(EncryptInput(key_id=KEY_ID, plaintext=b"x"))
        )

    assert not isinstance(caught.value, NotFoundException)
    assert len(controller.requests) == 1


async def test_a_key_that_never_appears_fails_at_the_deadline(
    mocked: Mocked, monkeypatch: pytest.MonkeyPatch
) -> None:
    """NotFound on every call ends in a TimeoutError at the deadline, polling at the interval."""
    monkeypatch.setattr(integration, "NEW_KEY_TIMEOUT", 0.5)
    monkeypatch.setattr(integration, "NEW_KEY_INTERVAL", 0.05)
    controller = mocked.controller
    controller.expect_request(headers=ENCRYPT).respond_with(
        400, JSON_HEADERS, NOT_FOUND
    )
    kms = mocked.kms

    started = time.monotonic()
    with pytest.raises(TimeoutError) as caught:
        await retry_while_key_propagates(
            lambda: kms.encrypt(EncryptInput(key_id=KEY_ID, plaintext=b"x"))
        )
    elapsed = time.monotonic() - started

    assert isinstance(caught.value.__cause__, NotFoundException)
    # A poll every 0.05 s for 0.5 s makes about 10 requests, not one in a tight loop.
    assert 2 <= len(controller.requests) <= 12
    assert 0.5 <= elapsed < 5.0
