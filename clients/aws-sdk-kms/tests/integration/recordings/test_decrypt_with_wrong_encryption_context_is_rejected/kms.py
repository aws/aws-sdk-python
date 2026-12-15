# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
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
                "Content-Length": "374",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "CiphertextBlob": "AQICAHihafRIGEtcC2PR7ZJSigGEJScZzUUnxM8044PkqKBDyAHI6UEkIeZWZRAXTJJY9f6kAAAAZDBiBgkqhkiG9w0BBwagVTBTAgEAME4GCSqGSIb3DQEHATAeBglghkgBZQMEAS4wEQQMj8GtbaoIucwZ/WqkAgEQgCHIrFl4gYDlSZInMjPcGtnO+HsUHDsTH05mmkOxgFk8bEs=",
                  "EncryptionAlgorithm": "SYMMETRIC_DEFAULT",
                  "KeyId": "arn:aws:kms:us-west-2:123456789012:key/00000000-0000-4000-8000-000000000001"
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("Decrypt")
        .times(1)
        .respond_with(
            status_code=400,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Cache-Control": "no-cache, no-store, must-revalidate, private",
                "Expires": "0",
                "Pragma": "no-cache",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "44",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "__type": "InvalidCiphertextException"
                }
                """
            ),
        )
    )
