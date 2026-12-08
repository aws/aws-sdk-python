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
                "Content-Length": "1062",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "CiphertextBlob": "AQICAHhgG9QOobOfIIQLpNoOXQg/nJnvnxOdyqvlW/xsf4sZRgGdtAaXGFNishKGvr+F0QOCAAACaDCCAmQGCSqGSIb3DQEHBqCCAlUwggJRAgEAMIICSgYJKoZIhvcNAQcBMB4GCWCGSAFlAwQBLjARBAwkmPYZmHgl47i60QYCARCAggIbECYnq2sH254M7YkvfZZ3Zt2TBNe2Jylmku/+vMSdIXOFSgjRVITiWUpgmi1G+Bf0KRRpZ6a8J88kfgg19PsxDU5kjARat2TIlNlVkFRj2c1+t0SspH8pwyQJUkwm5YHDFGWtsabSJEYEiMcZsOgMQiY+45QU2BFCyQwd3B9V45MxOBDR3bHnaheAWmI+OepS+8GY1OEEnOnohdfwGylkbl6+Qdmdlnubob+3VMozIdGQIeC9MsOXaPYuAL50W8uGCLu1JA5+aLWrQXFdVXXCO+IpE5yVg5p1yAfs/epgXIXGD8G4YxrT387u+9HdkXEdWamsZsLqdG3oReRcExnQHkuk7YtdXf/gSTff9d4QKgosk11EdvcPjUf0mi3ayqqdhgeBE6N+mo6mR+UsiR8sJDbcteMvxqjYW+EEwnqxitJp7tKunIhSr8kXg9plXKewQ5fryb30NyAAeZKup4DEcK5jtQiTxL6Q5Eo+3Z3UOXBQuyGaL7Sa0vB6uZXmIVbDkLPUzzfKE5TNcgKVMBJs4HowNObF+NSU4N27DRwkqEnzysAl6fhGUkdBsXesjBk+WvYM04mTSwSvTekDvZNSYsLG2nHyJrKsZZaYqw4HHgsNGYgXqdMAdHK1b/rTCjysmhPFREqz7mepnQyeKnv2NZzt6XL0TrNJLuN3QNr24jlPtUsbB1ftyS3xI81rB76nz5E78cORLFZWk1w=",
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
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Cache-Control": "no-cache, no-store, must-revalidate, private",
                "Expires": "0",
                "Pragma": "no-cache",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "954",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "EncryptionAlgorithm": "SYMMETRIC_DEFAULT",
                  "KeyId": "arn:aws:kms:us-west-2:123456789012:key/00000000-0000-4000-8000-000000000001",
                  "KeyMaterialId": "601bd40ea1b39f20840ba4da0e5d083f9c99ef9f139dcaabe55bfc6c7f8b1946",
                  "KeyOrigin": "AWS_KMS",
                  "Plaintext": "AAECAwQFBgcICQoLDA0ODxAREhMUFRYXGBkaGxwdHh8gISIjJCUmJygpKissLS4vMDEyMzQ1Njc4OTo7PD0+P0BBQkNERUZHSElKS0xNTk9QUVJTVFVWV1hZWltcXV5fYGFiY2RlZmdoaWprbG1ub3BxcnN0dXZ3eHl6e3x9fn+AgYKDhIWGh4iJiouMjY6PkJGSk5SVlpeYmZqbnJ2en6ChoqOkpaanqKmqq6ytrq+wsbKztLW2t7i5uru8vb6/wMHCw8TFxsfIycrLzM3Oz9DR0tPU1dbX2Nna29zd3t/g4eLj5OXm5+jp6uvs7e7v8PHy8/T19vf4+fr7/P3+/wABAgMEBQYHCAkKCwwNDg8QERITFBUWFxgZGhscHR4fICEiIyQlJicoKSorLC0uLzAxMjM0NTY3ODk6Ozw9Pj9AQUJDREVGR0hJSktMTU5PUFFSU1RVVldYWVpbXF1eX2BhYmNkZWZnaGlqa2xtbm9wcXJzdHV2d3h5ent8fX5/gIGCg4SFhoeIiYqLjI2Oj5CRkpOUlZaXmJmam5ydnp+goaKjpKWmp6ipqqusra6vsLGys7S1tre4ubq7vL2+v8DBwsPExcbHyMnKy8zNzs/Q0dLT1NXW19jZ2tvc3d7f4OHi4+Tl5ufo6err7O3u7/Dx8vP09fb3+Pn6+/z9/v8="
                }
                """
            ),
        )
    )
