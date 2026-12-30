# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Glacier's account ID default, API version header and payload hashes."""

from hashlib import sha256
from io import BytesIO

import pytest
from aws_sdk_glacier.aio.client import AsyncGlacierClient
from aws_sdk_glacier.aio.config import AsyncGlacierConfig
from aws_sdk_glacier.client import GlacierClient
from aws_sdk_glacier.config import GlacierConfig
from aws_sdk_glacier.models import ListVaultsInput
from smithy_core.aio.types import AsyncBytesReader
from smithy_core.exceptions import SmithyError
from smithy_test import mock
from smithy_test.aio import mock_async

REGION = "us-west-2"
MIB = 1024 * 1024
# Three 1 MiB chunks and a partial one, so the tree carries an odd hash up a level.
PAYLOAD = bytes(range(256)) * (MIB * 3 // 256) + b"tail"


def create_client() -> GlacierClient:
    return GlacierClient(GlacierConfig.resolve(region=REGION))


def tree_hash(payload: bytes) -> str:
    level = [
        sha256(payload[i : i + MIB]).digest() for i in range(0, len(payload), MIB)
    ] or [sha256().digest()]
    while len(level) > 1:
        level = [
            sha256(b"".join(level[i : i + 2])).digest() for i in range(0, len(level), 2)
        ]
    return level[0].hex()


def test_unset_account_id_sends_dash() -> None:
    """An unset account ID is sent as ``-``, the account of the credentials."""
    client = create_client()
    with mock(client) as controller:
        controller.expect_request(method="GET", path="/-/vaults")

        client.list_vaults()


def test_set_account_id_is_sent() -> None:
    """A set account ID is sent as is, and the caller's input is unchanged."""
    client = create_client()
    request = ListVaultsInput(account_id="123456789012")
    with mock(client) as controller:
        controller.expect_request(path="/123456789012/vaults")

        client.list_vaults(request)

    assert request.account_id == "123456789012"


def test_sends_api_version_header() -> None:
    """Every request names the API version."""
    client = create_client()
    with mock(client) as controller:
        controller.expect_request(path="/-/vaults/v")

        client.describe_vault(vault_name="v")

        fields = controller.requests[0].fields
        assert fields["x-amz-glacier-version"].as_string() == "2012-06-01"
        assert "x-amz-sha256-tree-hash" not in fields


@pytest.mark.parametrize("payload", [PAYLOAD, b""], ids=["multiple-chunks", "empty"])
def test_upload_sends_payload_hashes(payload: bytes) -> None:
    """An upload sends the SHA-256 and the tree hash of its payload."""
    client = create_client()
    with mock(client) as controller:
        controller.expect_request(method="POST", path="/-/vaults/v/archives")

        client.upload_archive(vault_name="v", body=payload)

        fields = controller.requests[0].fields
        assert fields["x-amz-content-sha256"].as_string() == sha256(payload).hexdigest()
        assert fields["x-amz-sha256-tree-hash"].as_string() == tree_hash(payload)


def test_non_upload_payload_has_no_hashes() -> None:
    """Only uploads send the payload hashes, not other operations with a payload."""
    client = create_client()
    with mock(client) as controller:
        controller.expect_request(method="PUT", path="/-/vaults/v/access-policy")

        client.set_vault_access_policy(vault_name="v")

        fields = controller.requests[0].fields
        assert "x-amz-content-sha256" not in fields
        assert "x-amz-sha256-tree-hash" not in fields


def test_hashes_seekable_file_from_its_position() -> None:
    """A file is hashed from where it is and returned there to be sent."""
    client = create_client()
    body = BytesIO(b"skip" + PAYLOAD)
    body.seek(4)
    with mock(client) as controller:
        controller.expect_request(method="PUT", path="/-/vaults/v/multipart-uploads/u")

        client.upload_multipart_part(vault_name="v", upload_id="u", body=body)

        fields = controller.requests[0].fields
        assert fields["x-amz-sha256-tree-hash"].as_string() == tree_hash(PAYLOAD)
    assert body.tell() == 4 + len(PAYLOAD)


def test_keeps_tree_hash_set_by_caller() -> None:
    """A tree hash set on the input is sent as is."""
    client = create_client()
    with mock(client) as controller:
        controller.expect_request(method="POST")

        client.upload_archive(vault_name="v", body=b"data", checksum="abc")

        fields = controller.requests[0].fields
        assert fields["x-amz-sha256-tree-hash"].as_string() == "abc"
        assert fields["x-amz-content-sha256"].as_string() == sha256(b"data").hexdigest()


async def test_async_client_sends_hashes_and_defaults() -> None:
    """The async client fills in the account ID and hashes a bytes payload."""
    config = await AsyncGlacierConfig.resolve(region=REGION)
    async with AsyncGlacierClient(config) as client:
        async with await mock_async(client) as controller:
            controller.expect_request(method="POST", path="/-/vaults/v/archives")

            await client.upload_archive(vault_name="v", body=PAYLOAD)

            fields = controller.requests[0].fields
            assert fields["x-amz-sha256-tree-hash"].as_string() == tree_hash(PAYLOAD)
            assert fields["x-amz-glacier-version"].as_string() == "2012-06-01"


async def test_async_stream_without_hashes_is_rejected() -> None:
    """An async stream can't be hashed before it's sent."""
    config = await AsyncGlacierConfig.resolve(region=REGION)
    async with AsyncGlacierClient(config) as client:
        async with await mock_async(client):
            with pytest.raises(SmithyError, match="seekable file"):
                await client.upload_archive(
                    vault_name="v", body=AsyncBytesReader(b"data")
                )
