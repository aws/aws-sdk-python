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
                  "ARN": "arn:aws:secretsmanager:us-west-2:123456789012:secret:aws-sdk-python-integ-b907bfcbe7124342-1Py48B",
                  "Name": "aws-sdk-python-integ-b907bfcbe7124342",
                  "VersionId": "00000000-0000-4000-8000-000000000001"
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("GetSecretValue")
        .times(11)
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
                  "ARN": "arn:aws:secretsmanager:us-west-2:123456789012:secret:aws-sdk-python-integ-b907bfcbe7124342-1Py48B",
                  "CreatedDate": 1796747369.023,
                  "Name": "aws-sdk-python-integ-b907bfcbe7124342",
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
            status_code=400,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Connection": "close",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "140",
            },
            body=cleandoc(
                r"""
                {
                  "__type": "InvalidRequestException",
                  "Message": "You can't perform this operation on the secret because it was marked for deletion."
                }
                """
            ),
        )
        .respond_with(
            status_code=400,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Connection": "close",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "140",
            },
            body=cleandoc(
                r"""
                {
                  "__type": "InvalidRequestException",
                  "Message": "You can't perform this operation on the secret because it was marked for deletion."
                }
                """
            ),
        )
        .respond_with(
            status_code=400,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Connection": "close",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "140",
            },
            body=cleandoc(
                r"""
                {
                  "__type": "InvalidRequestException",
                  "Message": "You can't perform this operation on the secret because it was marked for deletion."
                }
                """
            ),
        )
        .respond_with(
            status_code=400,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Connection": "close",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "140",
            },
            body=cleandoc(
                r"""
                {
                  "__type": "InvalidRequestException",
                  "Message": "You can't perform this operation on the secret because it was marked for deletion."
                }
                """
            ),
        )
        .respond_with(
            status_code=400,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Connection": "close",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "140",
            },
            body=cleandoc(
                r"""
                {
                  "__type": "InvalidRequestException",
                  "Message": "You can't perform this operation on the secret because it was marked for deletion."
                }
                """
            ),
        )
        .respond_with(
            status_code=400,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Connection": "close",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "140",
            },
            body=cleandoc(
                r"""
                {
                  "__type": "InvalidRequestException",
                  "Message": "You can't perform this operation on the secret because it was marked for deletion."
                }
                """
            ),
        )
        .respond_with(
            status_code=400,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Connection": "close",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "140",
            },
            body=cleandoc(
                r"""
                {
                  "__type": "InvalidRequestException",
                  "Message": "You can't perform this operation on the secret because it was marked for deletion."
                }
                """
            ),
        )
        .respond_with(
            status_code=400,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Connection": "close",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "140",
            },
            body=cleandoc(
                r"""
                {
                  "__type": "InvalidRequestException",
                  "Message": "You can't perform this operation on the secret because it was marked for deletion."
                }
                """
            ),
        )
        .respond_with(
            status_code=400,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Connection": "close",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "140",
            },
            body=cleandoc(
                r"""
                {
                  "__type": "InvalidRequestException",
                  "Message": "You can't perform this operation on the secret because it was marked for deletion."
                }
                """
            ),
        )
        .respond_with(
            status_code=400,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Connection": "close",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "108",
            },
            body=cleandoc(
                r"""
                {
                  "__type": "ResourceNotFoundException",
                  "Message": "Secrets Manager can't find the specified secret."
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
                  "ARN": "arn:aws:secretsmanager:us-west-2:123456789012:secret:aws-sdk-python-integ-b907bfcbe7124342-1Py48B",
                  "DeletionDate": 1796747369.521,
                  "Name": "aws-sdk-python-integ-b907bfcbe7124342"
                }
                """
            ),
        )
    )
