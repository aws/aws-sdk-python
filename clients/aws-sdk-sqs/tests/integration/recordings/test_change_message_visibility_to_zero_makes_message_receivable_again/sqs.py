# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("SendMessage")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "115",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "MD5OfMessageBody": "639849f6b123456789012b32434354fc",
                  "MessageId": "00000000-0000-4000-8000-000000000001"
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("ReceiveMessage")
        .times(2)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "630",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "Messages": [
                    {
                      "Body": "again",
                      "MD5OfBody": "639849f6b123456789012b32434354fc",
                      "MessageId": "00000000-0000-4000-8000-000000000001",
                      "ReceiptHandle": "AQEBTDMdiR0rmfkp9oRcNKX89z2b0o6LS5mpVqf2sEjlk3uadzD4+Y3q0OTfd8P7Q6QDMgXliBE84yrLAXTPZAox9vDIjy3nEuuq3UWENJEXQvca2PB075Jc5T0/nO+H+eAryKvan+3OtYw1ORAAglkiRtjEGZbf91OFLdJddDTl8FsXwyV1cwMYA4+7dq8DTrqBKojH2hJgRIMDnTxAIHZYiV5dA8U8Kliz4i8Gooafp9xLquwT1hrbvXmKHrSS1ivDzSxnv1FV2QDHmo5X89nyIqQUZatqKoPgYOMj/DdkuiTQ9B1KtS0XN+L13hjqAJmpQY/kNYE9nLBHjPy8aL2ogxOAeIDt/55jm49DMufyPPU9Ev5nbkc17Sznc7arLgEr189HdHewjzMMPW0hCdg9xMgaA6ZpyUjcgV2fjuydD/g="
                    }
                  ]
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "630",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "Messages": [
                    {
                      "Body": "again",
                      "MD5OfBody": "639849f6b123456789012b32434354fc",
                      "MessageId": "00000000-0000-4000-8000-000000000001",
                      "ReceiptHandle": "AQEBSkstuiYO5ERTM5V3wEy4tPqeQE+xe6LfNkXNnrfFU239lvj8JCWthQqT8bE/xkjcZDYWIWIoHTD3hYSnNQjUn+r7W60JpYMgQ/Gqvgce+gJpuJixoGgwpZrTsZceaY0sT4BAL3wkx8BQXerUG+7oUxlcAdKp5tSI7mRCjIWwVys2OPHGkm5dLmj0pYP7QTdWhC0xFfpEpORBWJiDeXtICf5z7Q0Mjyu7uIQ2gj+/M3OmH7mD1YRztIeSzrXAMaxpc5VGEckdfnplTJ5kOVpD4f/npmXcdDpopJNV0ymteeVImdxFBURkogyddZV/9Wd+NzioLdsVVgVAwypDNxLHUUW7/DTKwoNeCq3n/LN8kQkgWeSesTRIicBrYNJo4LjyiQ8DgDDj7nbrqjvMsuB2Qos05gypv3Nq7PBJ62flGVo="
                    }
                  ]
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("ChangeMessageVisibility")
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
