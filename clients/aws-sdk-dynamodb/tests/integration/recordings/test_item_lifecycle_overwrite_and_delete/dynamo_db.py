# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("PutItem")
        .times(2)
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "2",
                "Connection": "keep-alive",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "2745614147",
            },
            body=cleandoc(
                r"""
                {}
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "161",
                "Connection": "keep-alive",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "3204605082",
            },
            body=cleandoc(
                r"""
                {
                  "Attributes": {
                    "sk": {
                      "S": "a"
                    },
                    "v": {
                      "N": "1"
                    },
                    "pk": {
                      "S": "life-6b0bc59effea85de31626d71b213bb02"
                    }
                  }
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("DeleteItem")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "161",
                "Connection": "keep-alive",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "1093652848",
            },
            body=cleandoc(
                r"""
                {
                  "Attributes": {
                    "v": {
                      "N": "2"
                    },
                    "sk": {
                      "S": "a"
                    },
                    "pk": {
                      "S": "life-6b0bc59effea85de31626d71b213bb02"
                    }
                  }
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("GetItem")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "2",
                "Connection": "keep-alive",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "2745614147",
            },
            body=cleandoc(
                r"""
                {}
                """
            ),
        )
    )
