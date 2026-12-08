# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("BatchWriteItem")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "28",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "634061427",
            },
            body=cleandoc(
                r"""
                {
                  "UnprocessedItems": {}
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("Query")
        .times(3)
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "598",
                "Connection": "keep-alive",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "3252682091",
            },
            body=cleandoc(
                r"""
                {
                  "Count": 3,
                  "Items": [
                    {
                      "pk": {
                        "S": "query-ea0371b3d61fe33c785c259d1bbc6c8f"
                      },
                      "sk": {
                        "S": "item-00"
                      }
                    },
                    {
                      "pk": {
                        "S": "query-ea0371b3d61fe33c785c259d1bbc6c8f"
                      },
                      "sk": {
                        "S": "item-01"
                      }
                    },
                    {
                      "pk": {
                        "S": "query-ea0371b3d61fe33c785c259d1bbc6c8f"
                      },
                      "sk": {
                        "S": "item-02"
                      }
                    }
                  ],
                  "LastEvaluatedKey": {
                    "sk": {
                      "S": "item-02"
                    },
                    "pk": {
                      "S": "query-ea0371b3d61fe33c785c259d1bbc6c8f"
                    }
                  },
                  "ScannedCount": 3
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "598",
                "Connection": "keep-alive",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "3110416448",
            },
            body=cleandoc(
                r"""
                {
                  "Count": 3,
                  "Items": [
                    {
                      "pk": {
                        "S": "query-ea0371b3d61fe33c785c259d1bbc6c8f"
                      },
                      "sk": {
                        "S": "item-03"
                      }
                    },
                    {
                      "pk": {
                        "S": "query-ea0371b3d61fe33c785c259d1bbc6c8f"
                      },
                      "sk": {
                        "S": "item-04"
                      }
                    },
                    {
                      "pk": {
                        "S": "query-ea0371b3d61fe33c785c259d1bbc6c8f"
                      },
                      "sk": {
                        "S": "item-05"
                      }
                    }
                  ],
                  "LastEvaluatedKey": {
                    "pk": {
                      "S": "query-ea0371b3d61fe33c785c259d1bbc6c8f"
                    },
                    "sk": {
                      "S": "item-05"
                    }
                  },
                  "ScannedCount": 3
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "189",
                "Connection": "keep-alive",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "2541301521",
            },
            body=cleandoc(
                r"""
                {
                  "Count": 1,
                  "Items": [
                    {
                      "pk": {
                        "S": "query-ea0371b3d61fe33c785c259d1bbc6c8f"
                      },
                      "sk": {
                        "S": "item-06"
                      }
                    }
                  ],
                  "ScannedCount": 1
                }
                """
            ),
        )
    )
