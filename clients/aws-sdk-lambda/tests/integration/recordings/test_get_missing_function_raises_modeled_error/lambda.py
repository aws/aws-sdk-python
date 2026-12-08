# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("GetFunction")
        .times(1)
        .respond_with(
            status_code=404,
            headers={
                "Content-Type": "application/json",
                "Content-Length": "141",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amzn-ErrorType": "ResourceNotFoundException",
            },
            body=cleandoc(
                r"""
                {
                  "Type": "User",
                  "Message": "Function not found: arn:aws:lambda:us-west-2:123456789012:function:aws-sdk-python-integ-952e4fff505ae2f6"
                }
                """
            ),
        )
    )
