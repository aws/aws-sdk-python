# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("CreateSecret")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "218",
            },
            body=cleandoc(
                r"""
                {
                  "ARN": "arn:aws:secretsmanager:us-west-2:123456789012:secret:aws-sdk-python-integ-cb6c6105400889f1-NaZ8ei",
                  "Name": "aws-sdk-python-integ-cb6c6105400889f1",
                  "VersionId": "00000000-0000-4000-8000-000000000001"
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("GetSecretValue")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "660",
            },
            body=cleandoc(
                r"""
                {
                  "ARN": "arn:aws:secretsmanager:us-west-2:123456789012:secret:aws-sdk-python-integ-cb6c6105400889f1-NaZ8ei",
                  "CreatedDate": 1796747390.121,
                  "Name": "aws-sdk-python-integ-cb6c6105400889f1",
                  "SecretBinary": "AAECAwQFBgcICQoLDA0ODxAREhMUFRYXGBkaGxwdHh8gISIjJCUmJygpKissLS4vMDEyMzQ1Njc4OTo7PD0+P0BBQkNERUZHSElKS0xNTk9QUVJTVFVWV1hZWltcXV5fYGFiY2RlZmdoaWprbG1ub3BxcnN0dXZ3eHl6e3x9fn+AgYKDhIWGh4iJiouMjY6PkJGSk5SVlpeYmZqbnJ2en6ChoqOkpaanqKmqq6ytrq+wsbKztLW2t7i5uru8vb6/wMHCw8TFxsfIycrLzM3Oz9DR0tPU1dbX2Nna29zd3t/g4eLj5OXm5+jp6uvs7e7v8PHy8/T19vf4+fr7/P3+/w==",
                  "VersionId": "00000000-0000-4000-8000-000000000001",
                  "VersionStages": [
                    "AWSCURRENT"
                  ]
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("DeleteSecret")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "197",
            },
            body=cleandoc(
                r"""
                {
                  "ARN": "arn:aws:secretsmanager:us-west-2:123456789012:secret:aws-sdk-python-integ-cb6c6105400889f1-NaZ8ei",
                  "DeletionDate": 1796747390.331,
                  "Name": "aws-sdk-python-integ-cb6c6105400889f1"
                }
                """
            ),
        )
    )
