# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""The integration tests' teardown, against IAM wire responses."""

from urllib.parse import parse_qs

import pytest
from aws_sdk_iam.client import IAMClient
from aws_sdk_iam.config import IAMConfig
from aws_sdk_iam.models import DeleteConflictException
from smithy_core.exceptions import CallError
from smithy_test import HTTPMockController, mock

from ..integration import delete_entities

XML_HEADERS = {"content-type": "text/xml"}
NAMESPACE = "https://iam.amazonaws.com/doc/2010-05-08/"
METADATA = "<ResponseMetadata><RequestId>req</RequestId></ResponseMetadata>"


def _ok(action: str) -> str:
    return f'<{action}Response xmlns="{NAMESPACE}">{METADATA}</{action}Response>'


def _policies(*names: str) -> str:
    members = "".join(f"<member>{name}</member>" for name in names)
    return (
        f'<ListRolePoliciesResponse xmlns="{NAMESPACE}"><ListRolePoliciesResult>'
        f"<PolicyNames>{members}</PolicyNames><IsTruncated>false</IsTruncated>"
        f"</ListRolePoliciesResult>{METADATA}</ListRolePoliciesResponse>"
    )


def _error(code: str) -> str:
    return (
        f'<ErrorResponse xmlns="{NAMESPACE}">'
        f"<Error><Type>Sender</Type><Code>{code}</Code><Message>x</Message></Error>"
        "<RequestId>req</RequestId></ErrorResponse>"
    )


def _client() -> tuple[IAMClient, HTTPMockController]:
    # The default strategy makes 1 request for each of these errors.
    client = IAMClient(IAMConfig.resolve(region="us-east-1"))
    return client, mock(client)


def _answer(controller: HTTPMockController, status: int, body: str) -> None:
    controller.expect_request().respond_with(status, XML_HEADERS, body)


def _sent(controller: HTTPMockController) -> list[tuple[str, ...]]:
    """Each request's action and the names it carries, in the order sent."""
    sent: list[tuple[str, ...]] = []
    for request in controller.requests:
        assert isinstance(request.body, bytes)
        form = parse_qs(request.body.decode())
        names = [
            form[k][0] for k in ("UserName", "RoleName", "PolicyName") if k in form
        ]
        sent.append((form["Action"][0], *names))
    return sent


def test_deletes_every_user_and_role_after_a_failure() -> None:
    """A failed user and a failed role leave every other delete tried, then raise once."""
    client, controller = _client()
    _answer(controller, 200, _ok("DeleteUser"))
    _answer(controller, 409, _error("DeleteConflict"))
    _answer(controller, 200, _ok("DeleteUser"))
    _answer(controller, 200, _policies("inline"))
    _answer(controller, 200, _ok("DeleteRolePolicy"))
    _answer(controller, 400, _error("Throttling"))
    _answer(controller, 200, _policies())
    _answer(controller, 200, _ok("DeleteRole"))

    with pytest.raises(ExceptionGroup) as caught:
        delete_entities(client, ["u1", "u2", "u3"], ["r1", "r2"])

    assert _sent(controller) == [
        ("DeleteUser", "u1"),
        ("DeleteUser", "u2"),
        ("DeleteUser", "u3"),
        ("ListRolePolicies", "r1"),
        ("DeleteRolePolicy", "r1", "inline"),
        ("DeleteRole", "r1"),
        ("ListRolePolicies", "r2"),
        ("DeleteRole", "r2"),
    ]
    assert caught.value.message == "teardown could not delete: user u2, role r1"
    errors = caught.value.exceptions
    assert [type(e) for e in errors] == [DeleteConflictException, CallError]
    assert str(errors[1]).endswith("#DeleteRole - status: 400, code: Throttling")


def test_tries_the_next_role_when_listing_a_role_fails() -> None:
    """A role whose policies cannot be listed is not deleted, and the next role is."""
    client, controller = _client()
    _answer(controller, 400, _error("Throttling"))
    _answer(controller, 200, _policies())
    _answer(controller, 200, _ok("DeleteRole"))

    with pytest.raises(ExceptionGroup) as caught:
        delete_entities(client, [], ["r1", "r2"])

    assert _sent(controller) == [
        ("ListRolePolicies", "r1"),
        ("ListRolePolicies", "r2"),
        ("DeleteRole", "r2"),
    ]
    assert caught.value.message == "teardown could not delete: role r1"
    assert len(caught.value.exceptions) == 1


def test_treats_a_missing_user_role_or_policy_as_deleted() -> None:
    """NoSuchEntity means the entity is already gone, so the teardown goes on and passes."""
    client, controller = _client()
    _answer(controller, 404, _error("NoSuchEntity"))
    _answer(controller, 200, _ok("DeleteUser"))
    _answer(controller, 404, _error("NoSuchEntity"))
    _answer(controller, 200, _policies("inline"))
    _answer(controller, 404, _error("NoSuchEntity"))
    _answer(controller, 200, _ok("DeleteRole"))
    _answer(controller, 200, _policies())
    _answer(controller, 404, _error("NoSuchEntity"))

    delete_entities(client, ["u1", "u2"], ["r1", "r2", "r3"])

    assert _sent(controller) == [
        ("DeleteUser", "u1"),
        ("DeleteUser", "u2"),
        ("ListRolePolicies", "r1"),
        ("ListRolePolicies", "r2"),
        ("DeleteRolePolicy", "r2", "inline"),
        ("DeleteRole", "r2"),
        ("ListRolePolicies", "r3"),
        ("DeleteRole", "r3"),
    ]


def test_a_clean_teardown_raises_nothing() -> None:
    """Every delete succeeds: users first, then each role's policies and the role."""
    client, controller = _client()
    _answer(controller, 200, _ok("DeleteUser"))
    _answer(controller, 200, _policies("a", "b"))
    _answer(controller, 200, _ok("DeleteRolePolicy"))
    _answer(controller, 200, _ok("DeleteRolePolicy"))
    _answer(controller, 200, _ok("DeleteRole"))

    delete_entities(client, ["u1"], ["r1"])

    assert _sent(controller) == [
        ("DeleteUser", "u1"),
        ("ListRolePolicies", "r1"),
        ("DeleteRolePolicy", "r1", "a"),
        ("DeleteRolePolicy", "r1", "b"),
        ("DeleteRole", "r1"),
    ]


def test_does_nothing_without_registered_entities() -> None:
    """A test that registered nothing sends no request."""
    client, controller = _client()

    delete_entities(client, [], [])

    assert controller.requests == []
