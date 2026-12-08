# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("CreateAlias")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Cache-Control": "no-cache, no-store, must-revalidate, private",
                "Expires": "0",
                "Pragma": "no-cache",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "0",
                "connection": "keep-alive",
            },
            body=b"",
        )
    )
    (
        controller.expect_operation("DescribeKey")
        .times(2)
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
                    "CreationDate": 1796747400.798,
                    "CurrentKeyMaterialId": "a169f448184b5c0b63d1ed92528a0184252719cd4527c4cf34e383e4a8a043c8",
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
        .respond_with(
            status_code=400,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Cache-Control": "no-cache, no-store, must-revalidate, private",
                "Expires": "0",
                "Pragma": "no-cache",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "150",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "__type": "NotFoundException",
                  "message": "Alias arn:aws:kms:us-west-2:123456789012:alias/aws-sdk-python-integ-6711c7b9ce392a4c is not found."
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("ListAliases")
        .times(2)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Cache-Control": "no-cache, no-store, must-revalidate, private",
                "Expires": "0",
                "Pragma": "no-cache",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "380",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "AliasCount": 1,
                  "Aliases": [
                    {
                      "AliasArn": "arn:aws:kms:us-west-2:123456789012:alias/aws-sdk-python-integ-6711c7b9ce392a4c",
                      "AliasName": "alias/aws-sdk-python-integ-6711c7b9ce392a4c",
                      "CreationDate": 1796747402.945,
                      "LastUpdatedDate": 1796747402.945,
                      "TargetKeyId": "00000000-0000-4000-8000-000000000001"
                    }
                  ],
                  "Truncated": false
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Cache-Control": "no-cache, no-store, must-revalidate, private",
                "Expires": "0",
                "Pragma": "no-cache",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "60",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "AliasCount": 0,
                  "Aliases": [],
                  "Truncated": false
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("Encrypt")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Cache-Control": "no-cache, no-store, must-revalidate, private",
                "Expires": "0",
                "Pragma": "no-cache",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "378",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "CiphertextBlob": "AQICAHihafRIGEtcC2PR7ZJSigGEJScZzUUnxM8044PkqKBDyAExbTSC82EGzi5gwqf4aDXOAAAAZzBlBgkqhkiG9w0BBwagWDBWAgEAMFEGCSqGSIb3DQEHATAeBglghkgBZQMEAS4wEQQM40Y2qemZrgHc0FMPAgEQgCQxl0Laf9ZCLVI6CLQmjIX8Kah9TNSnn75janhK/wn/aAlwz4g=",
                  "EncryptionAlgorithm": "SYMMETRIC_DEFAULT",
                  "KeyId": "arn:aws:kms:us-west-2:123456789012:key/00000000-0000-4000-8000-000000000001"
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("DeleteAlias")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Cache-Control": "no-cache, no-store, must-revalidate, private",
                "Expires": "0",
                "Pragma": "no-cache",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "0",
                "connection": "keep-alive",
            },
            body=b"",
        )
    )
