# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("PutItem")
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
    (
        controller.expect_operation("GetItem")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "1104",
                "Connection": "keep-alive",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "2126505773",
            },
            body=cleandoc(
                r"""
                {
                  "Item": {
                    "blobs": {
                      "BS": [
                        "AAE=",
                        "/v8="
                      ]
                    },
                    "numbers": {
                      "NS": [
                        "-3",
                        "1",
                        "2.5"
                      ]
                    },
                    "pk": {
                      "S": "nested-61e96f78efbe5b87b21321bcf68cc862"
                    },
                    "strings": {
                      "SS": [
                        "a",
                        "b",
                        "ü"
                      ]
                    },
                    "data": {
                      "M": {
                        "attr1": {
                          "L": [
                            {
                              "S": "value1"
                            },
                            {
                              "L": [
                                {
                                  "M": {
                                    "attr12": {
                                      "S": "value2"
                                    }
                                  }
                                }
                              ]
                            }
                          ]
                        },
                        "attr2": {
                          "L": [
                            {
                              "B": "AA=="
                            },
                            {
                              "B": "Af8="
                            },
                            {
                              "NULL": true
                            },
                            {
                              "BOOL": true
                            },
                            {
                              "N": "-12500"
                            }
                          ]
                        }
                      }
                    },
                    "sk": {
                      "S": "bår"
                    }
                  }
                }
                """
            ),
        )
    )
