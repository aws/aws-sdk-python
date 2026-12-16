# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""GetRoleCredentials logic shared by the sync and async resolvers."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING

from smithy_aws_core.identity import AWSCredentialsIdentity
from smithy_core.exceptions import SmithyIdentityError

if TYPE_CHECKING:
    from aws_sdk_sso.models import GetRoleCredentialsInput, GetRoleCredentialsOutput


def role_credentials_input(
    *, account_id: str, role_name: str, access_token: str
) -> GetRoleCredentialsInput:
    from aws_sdk_sso.models import GetRoleCredentialsInput

    return GetRoleCredentialsInput(
        account_id=account_id, role_name=role_name, access_token=access_token
    )


def identity_from_response(
    response: GetRoleCredentialsOutput, *, account_id: str
) -> AWSCredentialsIdentity:
    """Convert a GetRoleCredentials response to an identity.

    The response's expiration is in epoch milliseconds, unlike the timestamp STS
    returns, so it's converted here.

    :raises SmithyIdentityError: If the response has no credentials or the
        credentials are incomplete.
    """
    credentials = response.role_credentials
    if (
        credentials is None
        or credentials.access_key_id is None
        or credentials.secret_access_key is None
        # ``expiration`` defaults to 0 in the model, so a missing member reads as 0,
        # which would make the credentials expire in 1970.
        or credentials.expiration is None
        or credentials.expiration <= 0
    ):
        raise SmithyIdentityError(
            "SSO GetRoleCredentials response did not contain complete credentials."
        )
    return AWSCredentialsIdentity(
        access_key_id=credentials.access_key_id,
        secret_access_key=credentials.secret_access_key,
        session_token=credentials.session_token,
        expiration=datetime.fromtimestamp(credentials.expiration / 1000, tz=UTC),
        account_id=account_id,
    )
