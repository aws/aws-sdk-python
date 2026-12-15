# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("GetId")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "68",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
            },
            body=cleandoc(
                r"""
                {
                  "IdentityId": "us-west-2:bd19050e-399d-c417-888e-9aece150a490"
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("DescribeIdentity")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "140",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
            },
            body=cleandoc(
                r"""
                {
                  "CreationDate": 1796747306.903,
                  "IdentityId": "us-west-2:bd19050e-399d-c417-888e-9aece150a490",
                  "LastModifiedDate": 1796747306.903
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("ListIdentities")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "256",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
            },
            body=cleandoc(
                r"""
                {
                  "Identities": [
                    {
                      "CreationDate": 1796747306.903,
                      "IdentityId": "us-west-2:bd19050e-399d-c417-888e-9aece150a490",
                      "LastModifiedDate": 1796747306.903
                    }
                  ],
                  "IdentityPoolId": "us-west-2:00000000-0000-4000-8000-000000000001"
                }
                """
            ),
        )
    )
