# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("CreateQueue")
        .times(3)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "112",
                "Connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "QueueUrl": "https://sqs.us-west-2.amazonaws.com/123456789012/aws-sdk-python-integ-list-e419b684237574ec0"
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "112",
                "Connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "QueueUrl": "https://sqs.us-west-2.amazonaws.com/123456789012/aws-sdk-python-integ-list-e419b684237574ec1"
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "112",
                "Connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "QueueUrl": "https://sqs.us-west-2.amazonaws.com/123456789012/aws-sdk-python-integ-list-e419b684237574ec2"
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("GetQueueUrl")
        .times(3)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "112",
                "Connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "QueueUrl": "https://sqs.us-west-2.amazonaws.com/123456789012/aws-sdk-python-integ-list-e419b684237574ec0"
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "112",
                "Connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "QueueUrl": "https://sqs.us-west-2.amazonaws.com/123456789012/aws-sdk-python-integ-list-e419b684237574ec1"
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "112",
                "Connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "QueueUrl": "https://sqs.us-west-2.amazonaws.com/123456789012/aws-sdk-python-integ-list-e419b684237574ec2"
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("DeleteQueue")
        .times(3)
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
