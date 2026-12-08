# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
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
                  "ARN": "arn:aws:secretsmanager:us-west-2:123456789012:secret:aws-sdk-python-integ-b907bfcbe7124342-1Py48B",
                  "Name": "aws-sdk-python-integ-b907bfcbe7124342",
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
        controller.expect_operation("ListSecretVersionIds")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "671",
            },
            body=cleandoc(
                r"""
                {
                  "ARN": "arn:aws:secretsmanager:us-west-2:123456789012:secret:aws-sdk-python-integ-b907bfcbe7124342-1Py48B",
                  "Name": "aws-sdk-python-integ-b907bfcbe7124342",
                  "Versions": [
                    {
                      "CreatedDate": 1796747369.38,
                      "KmsKeyIds": [
                        "DefaultEncryptionKey"
                      ],
                      "VersionId": "00000000-0000-4000-8000-000000000001",
                      "VersionStages": [
                        "AWSCURRENT"
                      ]
                    },
                    {
                      "CreatedDate": 1796747369.023,
                      "KmsKeyIds": [
                        "DefaultEncryptionKey"
                      ],
                      "LastAccessedDate": 1796688000.0,
                      "VersionId": "00000000-0000-4000-8000-000000000002",
                      "VersionStages": [
                        "AWSPREVIOUS"
                      ]
                    }
                  ]
                }
                """
            ),
        )
    )
