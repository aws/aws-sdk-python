# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("CreateIdentityPool")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "233",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
            },
            body=cleandoc(
                r"""
                {
                  "AllowUnauthenticatedIdentities": true,
                  "IdentityPoolId": "us-west-2:00000000-0000-4000-8000-000000000001",
                  "IdentityPoolName": "aws-sdk-python-integ-a4d4d7eee4d64777",
                  "IdentityPoolTags": {
                    "Purpose": "IntegTest"
                  }
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("DeleteIdentityPool")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "0",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
            },
            body=b"",
        )
    )
