# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Route 53 IDs returned with a resource-type prefix can be passed to the next request."""

from aws_sdk_route_53.aio.client import AsyncRoute53Client
from aws_sdk_route_53.aio.config import AsyncRoute53Config
from aws_sdk_route_53.client import Route53Client
from aws_sdk_route_53.config import Route53Config
from aws_sdk_route_53.models import (
    CreateHostedZoneInput,
    GetChangeInput,
    GetHostedZoneInput,
    ListHostedZonesInput,
)
from smithy_test import mock
from smithy_test.aio import mock_async

REGION = "us-east-1"


def create_client() -> Route53Client:
    return Route53Client(Route53Config.resolve(region=REGION))


def test_strips_hosted_zone_prefix_from_uri_label() -> None:
    """A /hostedzone/ ID from CreateHostedZone goes in the path without its prefix."""
    client = create_client()
    with mock(client) as controller:
        controller.expect_request(
            method="GET", path="/2013-04-01/hostedzone/Z08024242C5SDLCBZUPLJ"
        )

        client.get_hosted_zone(id="/hostedzone/Z08024242C5SDLCBZUPLJ")


def test_strips_change_prefix_from_uri_label() -> None:
    """A /change/ ID from ChangeInfo goes in the path without its prefix."""
    client = create_client()
    with mock(client) as controller:
        controller.expect_request(method="GET", path="/2013-04-01/change/C123")

        client.get_change(GetChangeInput(id="/change/C123"))


def test_strips_delegation_set_prefix_from_uri_label() -> None:
    """A /delegationset/ ID goes in the path without its prefix."""
    client = create_client()
    with mock(client) as controller:
        controller.expect_request(path="/2013-04-01/delegationset/N123")

        client.get_reusable_delegation_set(id="/delegationset/N123")


def test_strips_prefix_before_a_trailing_path_segment() -> None:
    """A hosted zone ID followed by more of the path is stripped."""
    client = create_client()
    with mock(client) as controller:
        controller.expect_request(path="/2013-04-01/hostedzone/Z123/rrset")

        client.list_resource_record_sets(hosted_zone_id="/hostedzone/Z123")


def test_strips_every_id_member_of_an_input() -> None:
    """Both ID labels of GetHostedZoneChangeBatch are stripped."""
    client = create_client()
    with mock(client) as controller:
        controller.expect_request(path="/2013-04-01/hostedzone/Z123/changebatches/C123")

        client.get_hosted_zone_change_batch(
            hosted_zone_id="/hostedzone/Z123", change_id="/change/C123"
        )


def test_leaves_unprefixed_id_unchanged() -> None:
    """An ID without a prefix is sent as is."""
    client = create_client()
    with mock(client) as controller:
        controller.expect_request(path="/2013-04-01/hostedzone/Z123")

        client.get_hosted_zone(id="Z123")


def test_strips_prefix_from_query_member() -> None:
    """A prefixed ID bound to the query string is sent without its prefix."""
    client = create_client()
    with mock(client) as controller:
        controller.expect_request(path="/2013-04-01/hostedzone")

        client.list_hosted_zones(delegation_set_id="/delegationset/N123")

        assert controller.requests[0].destination.query == "delegationsetid=N123"


def test_strips_prefix_from_body_member() -> None:
    """A prefixed ID serialized in the XML body is sent without its prefix."""
    client = create_client()
    with mock(client) as controller:
        controller.expect_request(method="POST", path="/2013-04-01/hostedzone")

        client.create_hosted_zone(
            name="example.com",
            caller_reference="ref",
            delegation_set_id="/delegationset/N123",
        )

        body = controller.requests[0].body
        assert isinstance(body, bytes)
        assert b"<DelegationSetId>N123</DelegationSetId>" in body


def test_does_not_mutate_caller_input() -> None:
    """The caller's input keeps its prefixed ID after the call."""
    client = create_client()
    request = GetHostedZoneInput(id="/hostedzone/Z123")
    with mock(client) as controller:
        controller.expect_request(path="/2013-04-01/hostedzone/Z123")

        client.get_hosted_zone(request)

    assert request.id == "/hostedzone/Z123"


def test_leaves_other_operations_unchanged() -> None:
    """Operations without a Route 53 ID member send their input as is."""
    client = create_client()
    request = CreateHostedZoneInput(name="example.com", caller_reference="a/b")
    with mock(client) as controller:
        controller.expect_request(method="POST")

        client.create_hosted_zone(request)

        body = controller.requests[0].body
        assert isinstance(body, bytes)
        assert b"<CallerReference>a/b</CallerReference>" in body


def test_input_with_unset_id_member_is_unchanged() -> None:
    """An operation whose ID member is unset sends no ID."""
    client = create_client()
    with mock(client) as controller:
        controller.expect_request(path="/2013-04-01/hostedzone")

        client.list_hosted_zones(ListHostedZonesInput(max_items=1))

        assert controller.requests[0].destination.query == "maxitems=1"


async def test_async_client_strips_prefix() -> None:
    """The async client strips the prefix too."""
    config = await AsyncRoute53Config.resolve(region=REGION)
    async with AsyncRoute53Client(config) as client:
        async with await mock_async(client) as controller:
            controller.expect_request(path="/2013-04-01/hostedzone/Z123")

            await client.get_hosted_zone(id="/hostedzone/Z123")
