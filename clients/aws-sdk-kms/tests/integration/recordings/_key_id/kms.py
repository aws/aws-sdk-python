# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("CreateKey")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Cache-Control": "no-cache, no-store, must-revalidate, private",
                "Expires": "0",
                "Pragma": "no-cache",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "704",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "KeyMetadata": {
                    "AWSAccountId": "123456789012",
                    "Arn": "arn:aws:kms:us-west-2:123456789012:key/00000000-0000-4000-8000-000000000001",
                    "CreationDate": 1796747422.092,
                    "CurrentKeyMaterialId": "601bd40ea1b39f20840ba4da0e5d083f9c99ef9f139dcaabe55bfc6c7f8b1946",
                    "CustomerMasterKeySpec": "SYMMETRIC_DEFAULT",
                    "Description": "aws-sdk-python integration tests",
                    "Enabled": true,
                    "EncryptionAlgorithms": [
                      "SYMMETRIC_DEFAULT"
                    ],
                    "KeyId": "00000000-0000-4000-8000-000000000001",
                    "KeyManager": "CUSTOMER",
                    "KeySpec": "SYMMETRIC_DEFAULT",
                    "KeyState": "Enabled",
                    "KeyUsage": "ENCRYPT_DECRYPT",
                    "MultiRegion": false,
                    "Origin": "AWS_KMS"
                  }
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("DescribeKey")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Cache-Control": "no-cache, no-store, must-revalidate, private",
                "Expires": "0",
                "Pragma": "no-cache",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "704",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "KeyMetadata": {
                    "AWSAccountId": "123456789012",
                    "Arn": "arn:aws:kms:us-west-2:123456789012:key/00000000-0000-4000-8000-000000000001",
                    "CreationDate": 1796747422.092,
                    "CurrentKeyMaterialId": "601bd40ea1b39f20840ba4da0e5d083f9c99ef9f139dcaabe55bfc6c7f8b1946",
                    "CustomerMasterKeySpec": "SYMMETRIC_DEFAULT",
                    "Description": "aws-sdk-python integration tests",
                    "Enabled": true,
                    "EncryptionAlgorithms": [
                      "SYMMETRIC_DEFAULT"
                    ],
                    "KeyId": "00000000-0000-4000-8000-000000000001",
                    "KeyManager": "CUSTOMER",
                    "KeySpec": "SYMMETRIC_DEFAULT",
                    "KeyState": "Enabled",
                    "KeyUsage": "ENCRYPT_DECRYPT",
                    "MultiRegion": false,
                    "Origin": "AWS_KMS"
                  }
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("ScheduleKeyDeletion")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Cache-Control": "no-cache, no-store, must-revalidate, private",
                "Expires": "0",
                "Pragma": "no-cache",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "187",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "DeletionDate": 1797352222.924,
                  "KeyId": "arn:aws:kms:us-west-2:123456789012:key/00000000-0000-4000-8000-000000000001",
                  "KeyState": "PendingDeletion",
                  "PendingWindowInDays": 7
                }
                """
            ),
        )
    )
