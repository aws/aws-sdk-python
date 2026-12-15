# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("SetQueueAttributes")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "0",
                "connection": "keep-alive",
            },
            body=b"",
        )
    )
    (
        controller.expect_operation("TagQueue")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "0",
                "connection": "keep-alive",
            },
            body=b"",
        )
    )
    (
        controller.expect_operation("GetQueueAttributes")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "545",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "Attributes": {
                    "QueueArn": "arn:aws:sqs:us-west-2:123456789012:aws-sdk-python-integ-1860dcc4267a88bb",
                    "ApproximateNumberOfMessages": "0",
                    "ApproximateNumberOfMessagesNotVisible": "0",
                    "ApproximateNumberOfMessagesDelayed": "0",
                    "CreatedTimestamp": "1796747142",
                    "LastModifiedTimestamp": "1796747144",
                    "VisibilityTimeout": "77",
                    "MaximumMessageSize": "1048576",
                    "MessageRetentionPeriod": "345600",
                    "DelaySeconds": "3",
                    "ReceiveMessageWaitTimeSeconds": "0",
                    "SqsManagedSseEnabled": "true"
                  }
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("ListQueueTags")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "66",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "Tags": {
                    "Extra": "yes",
                    "Purpose": "IntegTest"
                  }
                }
                """
            ),
        )
    )
