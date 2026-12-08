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
            status_code=400,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "290",
                "Connection": "keep-alive",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "4285642656",
            },
            body=cleandoc(
                r"""
                {
                  "__type": "com.amazonaws.dynamodb.v20120810#ConditionalCheckFailedException",
                  "Item": {
                    "owner": {
                      "S": "first"
                    },
                    "pk": {
                      "S": "cond-266a629af4cbe9574188ce2d0bc6dc85"
                    },
                    "sk": {
                      "S": "a"
                    }
                  },
                  "message": "The conditional request failed"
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
                "Content-Length": "163",
                "Connection": "keep-alive",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "4167641958",
            },
            body=cleandoc(
                r"""
                {
                  "Item": {
                    "pk": {
                      "S": "cond-266a629af4cbe9574188ce2d0bc6dc85"
                    },
                    "owner": {
                      "S": "first"
                    },
                    "sk": {
                      "S": "a"
                    }
                  }
                }
                """
            ),
        )
    )
