# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""The credentials resolver the async SSO and SSO OIDC clients are built with."""

from smithy_aws_core.identity import AWSCredentialsIdentity, AWSIdentityProperties
from smithy_core.aio.interfaces.identity import AsyncIdentityResolver
from smithy_core.exceptions import SmithyIdentityError

from .._token import UNUSED_CREDENTIALS_MESSAGE


class AsyncUnusedCredentialsResolver(
    AsyncIdentityResolver[AWSCredentialsIdentity, AWSIdentityProperties]
):
    """The credentials resolver for the SSO and SSO OIDC clients.

    Their calls are never signed, so this is never asked for credentials. Setting it
    keeps the clients from building their own default credential chain, which would
    include the SSO provider again.
    """

    async def get_identity(
        self, *, properties: AWSIdentityProperties
    ) -> AWSCredentialsIdentity:
        raise SmithyIdentityError(UNUSED_CREDENTIALS_MESSAGE)
