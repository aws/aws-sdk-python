# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Stack lifecycle and validation, from JS v3 cloudformation-features.e2e."""

import pytest
from aws_sdk_cloudformation.aio.client import AsyncCloudFormationClient
from aws_sdk_cloudformation.models import (
    CreateStackInput,
    DeleteStackInput,
    DescribeStackEventsInput,
    DescribeStacksOutput,
    Parameter,
    StackStatus,
    Tag,
    ValidateTemplateInput,
)
from smithy_core.exceptions import WaiterFailureError

from . import FAILING_TEMPLATE, QUEUE_TEMPLATE, STACK_WAITER_SETTINGS, unique_stack_name

pytestmark = pytest.mark.skip(
    reason="TODO: slow live stack waits; reintroduce as a recorded playback test."
)


async def test_create_describe_delete_stack(
    cloudformation: AsyncCloudFormationClient, created_stacks: list[str]
) -> None:
    """A stack created with a parameter and tag reaches CREATE_COMPLETE with its outputs, then deletes."""
    name = unique_stack_name()
    created = await cloudformation.create_stack(
        CreateStackInput(
            stack_name=name,
            template_body=QUEUE_TEMPLATE,
            parameters=[Parameter(parameter_key="Delay", parameter_value="1")],
            tags=[Tag(key="Purpose", value="IntegTest")],
        )
    )
    assert created.stack_id is not None
    created_stacks.append(created.stack_id)

    create_output = await cloudformation.wait_until_stack_create_complete(
        stack_name=created.stack_id, **STACK_WAITER_SETTINGS
    )
    assert create_output is not None and create_output.stacks
    stack = create_output.stacks[0]
    assert stack.stack_status == StackStatus.CREATE_COMPLETE
    assert stack.stack_name == name
    assert stack.stack_id == created.stack_id
    assert [(p.parameter_key, p.parameter_value) for p in stack.parameters or []] == [
        ("Delay", "1")
    ]
    assert [(t.key, t.value) for t in stack.tags or []] == [("Purpose", "IntegTest")]
    outputs = {o.output_key: o.output_value for o in stack.outputs or []}
    assert (outputs["QueueUrl"] or "").startswith("https://sqs.")

    await cloudformation.delete_stack(DeleteStackInput(stack_name=created.stack_id))
    # Deleted stacks stay describable by ID only.
    delete_output = await cloudformation.wait_until_stack_delete_complete(
        stack_name=created.stack_id, **STACK_WAITER_SETTINGS
    )
    # Described by ID, a deleted stack matches on its status rather than on the
    # ValidationError a stack name would get, so the waiter returns its output.
    assert delete_output is not None and delete_output.stacks
    deleted = delete_output.stacks[0]
    assert deleted.stack_status == StackStatus.DELETE_COMPLETE
    assert deleted.deletion_time is not None


async def test_failed_create_rolls_back_with_reason(
    cloudformation: AsyncCloudFormationClient, created_stacks: list[str]
) -> None:
    """A stack whose resource fails to create rolls back and records the failure in its events."""
    created = await cloudformation.create_stack(
        CreateStackInput(stack_name=unique_stack_name(), template_body=FAILING_TEMPLATE)
    )
    assert created.stack_id is not None
    created_stacks.append(created.stack_id)

    # The create waiter keeps polling through ROLLBACK_IN_PROGRESS and fails once the
    # stack settles in ROLLBACK_COMPLETE.
    with pytest.raises(WaiterFailureError) as failed:
        await cloudformation.wait_until_stack_create_complete(
            stack_name=created.stack_id, **STACK_WAITER_SETTINGS
        )
    rolled_back: DescribeStacksOutput = failed.value.last_output
    assert rolled_back.stacks
    assert rolled_back.stacks[0].stack_status == StackStatus.ROLLBACK_COMPLETE

    events = await cloudformation.describe_stack_events(
        DescribeStackEventsInput(stack_name=created.stack_id)
    )
    failures = [
        e
        for e in events.stack_events or []
        if e.resource_status == StackStatus.CREATE_FAILED
        and e.logical_resource_id == "Queue"
    ]
    assert failures
    assert failures[0].resource_status_reason


async def test_validate_template_reports_parameters_and_description(
    cloudformation: AsyncCloudFormationClient,
) -> None:
    """ValidateTemplate returns the template's description and parameter declarations."""
    result = await cloudformation.validate_template(
        ValidateTemplateInput(template_body=QUEUE_TEMPLATE)
    )
    assert result.description == "aws-sdk-python integration test"
    assert [(p.parameter_key, p.default_value) for p in result.parameters or []] == [
        ("Delay", "0")
    ]
