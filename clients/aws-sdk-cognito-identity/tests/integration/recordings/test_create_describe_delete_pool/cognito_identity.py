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
                  "IdentityPoolName": "aws-sdk-python-integ-388728f294aa7563",
                  "IdentityPoolTags": {
                    "Purpose": "IntegTest"
                  }
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("DescribeIdentityPool")
        .times(3)
        .respond_with(
            status_code=200,
            headers={
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "437",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
            },
            body=cleandoc(
                r"""
                {
                  "AllowUnauthenticatedIdentities": true,
                  "CreationDate": 1796747305.138,
                  "IdentityPoolArn": "arn:aws:cognito-identity:us-west-2:123456789012:identitypool/us-west-2:00000000-0000-4000-8000-000000000001",
                  "IdentityPoolId": "us-west-2:00000000-0000-4000-8000-000000000001",
                  "IdentityPoolName": "aws-sdk-python-integ-388728f294aa7563",
                  "IdentityPoolTags": {
                    "Purpose": "IntegTest"
                  },
                  "LastModifiedDate": 1796747305.138
                }
                """
            ),
        )
        .respond_with(
            status_code=400,
            headers={
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "132",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
                "x-amzn-ErrorType": "ResourceNotFoundException:",
                "x-amzn-ErrorMessage": "IdentityPool 'us-west-2:00000000-0000-4000-8000-000000000001' not found.",
            },
            body=cleandoc(
                r"""
                {
                  "__type": "ResourceNotFoundException",
                  "message": "IdentityPool 'us-west-2:00000000-0000-4000-8000-000000000001' not found."
                }
                """
            ),
        )
        .respond_with(
            status_code=400,
            headers={
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "132",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
                "x-amzn-ErrorType": "ResourceNotFoundException:",
                "x-amzn-ErrorMessage": "IdentityPool 'us-west-2:00000000-0000-4000-8000-000000000001' not found.",
            },
            body=cleandoc(
                r"""
                {
                  "__type": "ResourceNotFoundException",
                  "message": "IdentityPool 'us-west-2:00000000-0000-4000-8000-000000000001' not found."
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
