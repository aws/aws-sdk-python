# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Marker pagination, from JS v3 rds-features.e2e."""

from aws_sdk_rds.aio.client import AsyncRDSClient
from aws_sdk_rds.models import DescribeReservedDBInstancesOfferingsInput


async def test_reserved_offerings_span_multiple_pages(rds: AsyncRDSClient) -> None:
    """Following the marker returns more than one page of distinct offerings."""
    offering_ids: list[str] = []
    pages = 0
    async for page in rds.paginate_describe_reserved_db_instances_offerings(
        DescribeReservedDBInstancesOfferingsInput(max_records=20)
    ):
        pages += 1
        offerings = page.reserved_db_instances_offerings or []
        # A page can come back empty with a marker, so only the total must exceed one page.
        assert len(offerings) <= 20
        offering_ids.extend(
            o.reserved_db_instances_offering_id
            for o in offerings
            if o.reserved_db_instances_offering_id is not None
        )
        # More than one full page of offerings proves the marker is followed.
        if len(offering_ids) > 20:
            break

    assert pages > 1
    assert len(offering_ids) > 20
    assert len(offering_ids) == len(set(offering_ids))
