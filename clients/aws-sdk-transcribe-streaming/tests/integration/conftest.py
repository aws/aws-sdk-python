# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Pytest fixtures for Transcribe Streaming integration tests.

Creates and tears down an IAM role and S3 bucket needed for medical scribe
integration tests once per test session. The ``healthscribe_resources``
fixture provides the role ARN and bucket name.
"""

import json
from collections.abc import AsyncIterator
from pathlib import Path

import pytest
from aws_sdk_iam.aio.client import AsyncIAMClient
from aws_sdk_iam.aio.config import AsyncIAMConfig
from aws_sdk_iam.models import NoSuchEntityException
from aws_sdk_iam.models import Tag as IAMTag
from aws_sdk_s3.aio.client import AsyncS3Client
from aws_sdk_s3.aio.config import AsyncS3Config
from aws_sdk_s3.models import Delete, NoSuchBucket, ObjectIdentifier, Tagging
from aws_sdk_s3.models import Tag as S3Tag
from aws_sdk_sts.aio.client import AsyncSTSClient
from aws_sdk_sts.aio.config import AsyncSTSConfig
from recording import (
    instrumented_async,
    pytest_configure as pytest_configure,
    pytest_runtest_makereport as pytest_runtest_makereport,
    recording_async,
    recording_scope as recording_scope,
    unique_hex,
)

REGION = "us-east-1"

# Tags applied to all resources so orphaned resources from interrupted
# test runs can be discovered and cleaned up.
_TAGS = {"Purpose": "IntegTest"}
_POLICY_NAME = "healthscribe-s3-access"


@pytest.fixture(scope="session")
async def healthscribe_resources() -> AsyncIterator[tuple[str, str]]:
    """Create HealthScribe resources for the test session and delete them after."""
    async with recording_async(_RECORDINGS / "_healthscribe_resources"):
        # Shortened to keep the IAM role name under the 64-character limit.
        unique_suffix = unique_hex()
        role_name = f"integ-test-transcribe-streaming-role-{unique_suffix}"
        bucket_name = f"integ-test-transcribe-streaming-bucket-{unique_suffix}"
        iam = await instrumented_async(
            AsyncIAMClient(config=await AsyncIAMConfig.resolve(region=REGION))
        )
        s3 = await instrumented_async(
            AsyncS3Client(config=await AsyncS3Config.resolve(region=REGION))
        )
        sts = await instrumented_async(
            AsyncSTSClient(config=await AsyncSTSConfig.resolve(region=REGION))
        )
        async with iam, s3, sts:
            try:
                account_id = (await sts.get_caller_identity()).account
                await s3.create_bucket(bucket=bucket_name)
                await s3.put_bucket_tagging(
                    bucket=bucket_name,
                    tagging=Tagging(
                        tag_set=[S3Tag(key=k, value=v) for k, v in _TAGS.items()]
                    ),
                )
                await _create_iam_role(iam, role_name, bucket_name)
                yield f"arn:aws:iam::{account_id}:role/{role_name}", bucket_name
            finally:
                await _delete_healthscribe_resources(iam, s3, role_name, bucket_name)


async def _create_iam_role(
    iam: AsyncIAMClient, role_name: str, bucket_name: str
) -> None:
    """Create an IAM role with S3 PutObject access for Transcribe Streaming."""
    trust_policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Effect": "Allow",
                "Principal": {"Service": ["transcribe.streaming.amazonaws.com"]},
                "Action": "sts:AssumeRole",
            }
        ],
    }
    await iam.create_role(
        role_name=role_name,
        assume_role_policy_document=json.dumps(trust_policy),
        tags=[IAMTag(key=k, value=v) for k, v in _TAGS.items()],
    )

    permissions_policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Action": ["s3:PutObject"],
                "Resource": [
                    f"arn:aws:s3:::{bucket_name}",
                    f"arn:aws:s3:::{bucket_name}/*",
                ],
                "Effect": "Allow",
            }
        ],
    }
    await iam.put_role_policy(
        role_name=role_name,
        policy_name=_POLICY_NAME,
        policy_document=json.dumps(permissions_policy),
    )


async def _delete_healthscribe_resources(
    iam: AsyncIAMClient, s3: AsyncS3Client, role_name: str, bucket_name: str
) -> None:
    """Empty and delete the bucket, then delete the role and its inline policy."""
    try:
        token: str | None = None
        while True:
            page = await s3.list_objects_v2(
                bucket=bucket_name, continuation_token=token
            )
            if page.contents:
                await s3.delete_objects(
                    bucket=bucket_name,
                    delete=Delete(
                        objects=[
                            ObjectIdentifier(key=o.key) for o in page.contents if o.key
                        ]
                    ),
                )
            token = page.next_continuation_token
            if not page.is_truncated:
                break
        await s3.delete_bucket(bucket=bucket_name)
    except NoSuchBucket:
        pass

    try:
        await iam.delete_role_policy(role_name=role_name, policy_name=_POLICY_NAME)
    except NoSuchEntityException:
        pass
    try:
        await iam.delete_role(role_name=role_name)
    except NoSuchEntityException:
        pass


_RECORDINGS = Path(__file__).parent / "recordings"
