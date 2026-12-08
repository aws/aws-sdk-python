# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("CreateQueue")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "106",
                "Connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "QueueUrl": "https://sqs.us-west-2.amazonaws.com/123456789012/aws-sdk-python-integ-1860dcc4267a88bb"
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("GetQueueUrl")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "106",
                "Connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "QueueUrl": "https://sqs.us-west-2.amazonaws.com/123456789012/aws-sdk-python-integ-1860dcc4267a88bb"
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("DeleteQueue")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "0",
                "Connection": "keep-alive",
            },
            body=b"",
        )
    )
