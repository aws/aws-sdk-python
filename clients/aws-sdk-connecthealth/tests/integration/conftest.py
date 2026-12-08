# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Pytest fixtures for ConnectHealth integration tests.

Creates and tears down a ConnectHealth Domain with an ACTIVE Subscription
once per test session. The ``connecthealth_resources`` fixture adds the S3
bucket the streaming session writes to.
"""

from collections.abc import AsyncIterator
from pathlib import Path

import pytest
from aws_sdk_s3.aio.client import AsyncS3Client
from aws_sdk_s3.aio.config import AsyncS3Config
from aws_sdk_s3.models import Delete, NoSuchBucket, ObjectIdentifier
from recording import (
    instrumented_async,
    pytest_configure as pytest_configure,
    pytest_runtest_makereport as pytest_runtest_makereport,
    recording_async,
    recording_scope as recording_scope,
    unique_hex,
)
from waiters import wait_until

from aws_sdk_connecthealth.aio.client import AsyncConnectHealthClient
from aws_sdk_connecthealth.models import SubscriptionStatus

from . import (
    REGION,
    ConnectHealthDomain,
    ConnectHealthResources,
    create_connecthealth_client,
)

# Tags applied to all resources so orphaned resources from interrupted
# test runs can be discovered and cleaned up.
_TAGS = {"Purpose": "IntegTest"}

_SUBSCRIPTION_POLL_INTERVAL_SECONDS = 5
_SUBSCRIPTION_POLL_TIMEOUT_SECONDS = 300


async def _wait_for_subscription_inactive(
    client: AsyncConnectHealthClient, domain_id: str, subscription_id: str
) -> None:
    """Wait for a Subscription to report INACTIVE.

    DeleteDomain rejects a Domain whose Subscription is not yet deactivated.

    Args:
        client: A ConnectHealth client.
        domain_id: The parent Domain ID.
        subscription_id: The Subscription ID to poll.
    """

    async def read() -> bool:
        response = await client.get_subscription(
            domain_id=domain_id, subscription_id=subscription_id
        )
        return (
            response.subscription is not None
            and response.subscription.status == SubscriptionStatus.INACTIVE
        )

    await wait_until(
        read,
        lambda inactive: inactive,
        interval=_SUBSCRIPTION_POLL_INTERVAL_SECONDS,
        timeout=_SUBSCRIPTION_POLL_TIMEOUT_SECONDS,
    )


async def _create_connecthealth_resources(
    client: AsyncConnectHealthClient, domain_name: str
) -> tuple[str, str]:
    """Create a ConnectHealth Domain and an ACTIVE Subscription.

    Args:
        client: A ConnectHealth client.
        domain_name: The name of the Domain to create.

    Returns:
        Tuple of (domain_id, subscription_id).
    """
    domain_response = await client.create_domain(name=domain_name, tags=_TAGS)
    domain_id = domain_response.domain_id

    subscription_response = await client.create_subscription(domain_id=domain_id)
    return domain_id, subscription_response.subscription_id


async def _delete_connecthealth_resources(
    client: AsyncConnectHealthClient, domain_id: str | None, subscription_id: str | None
) -> None:
    """Deactivate the Subscription, then delete the Domain.

    Args:
        client: A ConnectHealth client.
        domain_id: The Domain ID to delete, or None if creation failed.
        subscription_id: The Subscription ID to deactivate, or None if
            creation failed.
    """
    if domain_id and subscription_id:
        await client.deactivate_subscription(
            domain_id=domain_id, subscription_id=subscription_id
        )
        await _wait_for_subscription_inactive(client, domain_id, subscription_id)
    if domain_id:
        await client.delete_domain(domain_id=domain_id)


async def _create_s3_bucket(s3: AsyncS3Client, bucket_name: str) -> None:
    """Create and tag the S3 bucket used by the streaming session."""
    await s3.create_bucket(
        bucket=bucket_name,
        create_bucket_configuration={
            "tags": [{"key": k, "value": v} for k, v in _TAGS.items()]
        },
    )


async def _delete_s3_bucket(s3: AsyncS3Client, bucket_name: str) -> None:
    """Empty and delete the S3 bucket."""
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


@pytest.fixture(scope="session")
async def connecthealth_domain() -> AsyncIterator[ConnectHealthDomain]:
    """Create a Domain with an ACTIVE Subscription for the test session and delete it after."""
    async with recording_async(_RECORDINGS / "_connecthealth_domain"):
        domain_name = f"integ-test-connecthealth-domain-{unique_hex()}"
        async with await create_connecthealth_client(REGION) as client:
            domain_id: str | None = None
            subscription_id: str | None = None
            try:
                domain_id, subscription_id = await _create_connecthealth_resources(
                    client, domain_name
                )
                yield domain_id, subscription_id
            finally:
                await _delete_connecthealth_resources(
                    client, domain_id, subscription_id
                )


@pytest.fixture(scope="session")
async def connecthealth_resources(
    connecthealth_domain: ConnectHealthDomain,
) -> AsyncIterator[ConnectHealthResources]:
    """Add the S3 bucket the streaming session writes clinical notes to."""
    async with recording_async(_RECORDINGS / "_connecthealth_resources"):
        domain_id, subscription_id = connecthealth_domain
        bucket_name = f"integ-test-connecthealth-bucket-{unique_hex()}"
        s3 = await instrumented_async(
            AsyncS3Client(config=await AsyncS3Config.resolve(region=REGION))
        )
        async with s3:
            try:
                await _create_s3_bucket(s3, bucket_name)
                yield domain_id, subscription_id, f"s3://{bucket_name}/clinical-notes/"
            finally:
                await _delete_s3_bucket(s3, bucket_name)


_RECORDINGS = Path(__file__).parent / "recordings"
