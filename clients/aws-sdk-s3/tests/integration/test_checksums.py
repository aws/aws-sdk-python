# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Flexible checksums, from JS v3 middleware-flexible-checksums and checksum-s3."""

import os

import pytest
from aws_sdk_s3.aio.client import AsyncS3Client
from aws_sdk_s3.models import (
    ChecksumAlgorithm,
    ChecksumMode,
    GetObjectInput,
    HeadObjectInput,
    PutObjectInput,
)

from . import read_body, run_concurrently

# Algorithms the client computes itself; MD5 must be supplied by the caller.
_ALGORITHMS = [
    ChecksumAlgorithm.CRC32,
    ChecksumAlgorithm.CRC32_C,
    ChecksumAlgorithm.CRC64_NVME,
    ChecksumAlgorithm.SHA1,
    ChecksumAlgorithm.SHA256,
    ChecksumAlgorithm.SHA512,
    ChecksumAlgorithm.XXHASH64,
    ChecksumAlgorithm.XXHASH3,
    ChecksumAlgorithm.XXHASH128,
]

# Framing doesn't depend on the algorithm, so one algorithm covers the aws-chunked
# chunk boundary, and the others cover empty and one-byte bodies.
_CHUNK_SIZE = 64 * 1024
_SIZES = [
    *((algorithm, size) for algorithm in _ALGORITHMS for size in (0, 1)),
    *(
        (ChecksumAlgorithm.CRC64_NVME, size)
        for size in (_CHUNK_SIZE - 1, _CHUNK_SIZE, _CHUNK_SIZE + 1)
    ),
]


async def test_put_and_validate(s3: AsyncS3Client, bucket: str) -> None:
    """Each algorithm's checksum is returned by PutObject and matches on GetObject."""

    async def put_and_validate(algorithm: ChecksumAlgorithm) -> None:
        key = f"checksums/{algorithm.value}/{os.urandom(4).hex()}"
        body = os.urandom(4096)
        put = await s3.put_object(
            PutObjectInput(
                bucket=bucket, key=key, body=body, checksum_algorithm=algorithm
            )
        )
        field = _checksum_field(algorithm)
        sent = getattr(put, field)
        assert sent

        output = await s3.get_object(
            GetObjectInput(bucket=bucket, key=key, checksum_mode=ChecksumMode.ENABLED)
        )
        assert output.body is not None
        assert await read_body(output.body) == body
        assert getattr(output, field) == sent

    await run_concurrently(
        {algorithm.value: put_and_validate(algorithm) for algorithm in _ALGORITHMS}
    )


async def test_round_trip_across_byte_lengths(s3: AsyncS3Client, bucket: str) -> None:
    """Bodies of each size in _SIZES read back unchanged with their checksum validated."""

    async def round_trip(algorithm: ChecksumAlgorithm, size: int) -> None:
        key = f"checksums/sizes/{algorithm.value}/{size}"
        body = os.urandom(size)
        await s3.put_object(
            PutObjectInput(
                bucket=bucket, key=key, body=body, checksum_algorithm=algorithm
            )
        )
        output = await s3.get_object(
            GetObjectInput(bucket=bucket, key=key, checksum_mode=ChecksumMode.ENABLED)
        )
        assert output.body is not None
        assert await read_body(output.body) == body

    await run_concurrently(
        {
            f"{algorithm.value} with {size} bytes": round_trip(algorithm, size)
            for algorithm, size in _SIZES
        }
    )


async def test_default_request_checksum_is_crc64_nvme(
    s3: AsyncS3Client, bucket: str
) -> None:
    key = f"checksums/default/{os.urandom(4).hex()}"
    put = await s3.put_object(PutObjectInput(bucket=bucket, key=key, body=b"default"))
    assert put.checksum_crc64_nvme

    head = await s3.head_object(
        HeadObjectInput(bucket=bucket, key=key, checksum_mode=ChecksumMode.ENABLED)
    )
    assert head.checksum_crc64_nvme == put.checksum_crc64_nvme


@pytest.mark.skip(
    reason="Request checksums for bodies of unknown length are not implemented."
)
async def test_unknown_length_stream_with_trailing_checksum() -> None: ...


def _checksum_field(algorithm: ChecksumAlgorithm) -> str:
    return "checksum_" + {
        ChecksumAlgorithm.CRC32_C: "crc32_c",
        ChecksumAlgorithm.CRC64_NVME: "crc64_nvme",
    }.get(algorithm, algorithm.value.lower())
