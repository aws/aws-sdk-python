# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Live IAM integration tests, written once and run in both sync and async modes."""

import uuid
from collections.abc import Iterable
from contextlib import suppress

from aws_sdk_iam.aio.client import AsyncIAMClient
from aws_sdk_iam.aio.config import AsyncIAMConfig
from aws_sdk_iam.client import IAMClient
from aws_sdk_iam.config import IAMConfig
from aws_sdk_iam.models import (
    DeleteRoleInput,
    DeleteRolePolicyInput,
    DeleteUserInput,
    ListRolePoliciesInput,
    NoSuchEntityException,
    Tag,
)
from retries import iam_retry_strategy

REGION = "us-west-2"

# Lets an interrupted run's leftovers be found and removed.
NAME_PREFIX = "aws-sdk-python-integ-"

INTEG_TAG = Tag(key="Purpose", value="IntegTest")


def unique_name(infix: str = "") -> str:
    return f"{NAME_PREFIX}{infix}{uuid.uuid4().hex[:16]}"


async def create_async_client() -> AsyncIAMClient:
    config = await AsyncIAMConfig.resolve(
        region=REGION, retry_strategy=iam_retry_strategy()
    )
    return AsyncIAMClient(config=config)


def create_sync_client() -> IAMClient:
    config = IAMConfig.resolve(region=REGION, retry_strategy=iam_retry_strategy())
    return IAMClient(config=config)


def delete_entities(
    client: IAMClient, users: Iterable[str], roles: Iterable[str]
) -> None:
    """Deletes each user, then each role, trying every one even after a failure.

    A NoSuchEntity error counts as deleted, since the entity is already gone.

    :raises ExceptionGroup: If a user or role could not be deleted, after every one
        was tried. Its message names each one, so a leak fails the run.
    """
    failed: list[str] = []
    errors: list[Exception] = []
    for user in users:
        try:
            client.delete_user(DeleteUserInput(user_name=user))
        except NoSuchEntityException:
            pass
        except Exception as error:
            failed.append(f"user {user}")
            errors.append(error)
    for role in roles:
        try:
            _delete_role(client, role)
        except NoSuchEntityException:
            pass
        except Exception as error:
            failed.append(f"role {role}")
            errors.append(error)
    if errors:
        raise ExceptionGroup(f"teardown could not delete: {', '.join(failed)}", errors)


def _delete_role(client: IAMClient, role: str) -> None:
    # A role with inline policies cannot be deleted.
    policies = client.list_role_policies(ListRolePoliciesInput(role_name=role))
    for policy in policies.policy_names:
        # A policy that is already gone does not keep the role.
        with suppress(NoSuchEntityException):
            client.delete_role_policy(
                DeleteRolePolicyInput(role_name=role, policy_name=policy)
            )
    client.delete_role(DeleteRoleInput(role_name=role))
