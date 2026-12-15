# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("GetSecretValue")
        .times(4)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "327",
            },
            body=cleandoc(
                r"""
                {
                  "ARN": "arn:aws:secretsmanager:us-west-2:123456789012:secret:aws-sdk-python-integ-c7b72806aef97b0b-SlPhvB",
                  "CreatedDate": 1796747329.295,
                  "Name": "aws-sdk-python-integ-c7b72806aef97b0b",
                  "SecretString": "first-value",
                  "VersionId": "00000000-0000-4000-8000-000000000001",
                  "VersionStages": [
                    "AWSCURRENT"
                  ]
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "328",
            },
            body=cleandoc(
                r"""
                {
                  "ARN": "arn:aws:secretsmanager:us-west-2:123456789012:secret:aws-sdk-python-integ-c7b72806aef97b0b-SlPhvB",
                  "CreatedDate": 1796747329.813,
                  "Name": "aws-sdk-python-integ-c7b72806aef97b0b",
                  "SecretString": "second-value",
                  "VersionId": "00000000-0000-4000-8000-000000000002",
                  "VersionStages": [
                    "AWSCURRENT"
                  ]
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "328",
            },
            body=cleandoc(
                r"""
                {
                  "ARN": "arn:aws:secretsmanager:us-west-2:123456789012:secret:aws-sdk-python-integ-c7b72806aef97b0b-SlPhvB",
                  "CreatedDate": 1796747329.295,
                  "Name": "aws-sdk-python-integ-c7b72806aef97b0b",
                  "SecretString": "first-value",
                  "VersionId": "00000000-0000-4000-8000-000000000001",
                  "VersionStages": [
                    "AWSPREVIOUS"
                  ]
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "328",
            },
            body=cleandoc(
                r"""
                {
                  "ARN": "arn:aws:secretsmanager:us-west-2:123456789012:secret:aws-sdk-python-integ-c7b72806aef97b0b-SlPhvB",
                  "CreatedDate": 1796747329.295,
                  "Name": "aws-sdk-python-integ-c7b72806aef97b0b",
                  "SecretString": "first-value",
                  "VersionId": "00000000-0000-4000-8000-000000000001",
                  "VersionStages": [
                    "AWSPREVIOUS"
                  ]
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("PutSecretValue")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "261",
            },
            body=cleandoc(
                r"""
                {
                  "ARN": "arn:aws:secretsmanager:us-west-2:123456789012:secret:aws-sdk-python-integ-c7b72806aef97b0b-SlPhvB",
                  "Name": "aws-sdk-python-integ-c7b72806aef97b0b",
                  "VersionId": "00000000-0000-4000-8000-000000000002",
                  "VersionStages": [
                    "AWSCURRENT"
                  ]
                }
                """
            ),
        )
    )
