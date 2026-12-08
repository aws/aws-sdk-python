# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("BatchWriteItem")
        .times(2)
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
        controller.expect_operation("BatchGetItem")
        .times(2)
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "4891",
                "Connection": "keep-alive",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "229052253",
            },
            body=cleandoc(
                r"""
                {
                  "Responses": {
                    "aws-sdk-python-integ-49e434ec7e6cadce": [
                      {
                        "pk": {
                          "S": "batch-f5766c99f86bc1c7240023854bee30d4"
                        },
                        "n": {
                          "N": "1"
                        },
                        "sk": {
                          "S": "01"
                        }
                      },
                      {
                        "pk": {
                          "S": "batch-f5766c99f86bc1c7240023854bee30d4"
                        },
                        "n": {
                          "N": "23"
                        },
                        "sk": {
                          "S": "23"
                        }
                      },
                      {
                        "pk": {
                          "S": "batch-f5766c99f86bc1c7240023854bee30d4"
                        },
                        "n": {
                          "N": "17"
                        },
                        "sk": {
                          "S": "17"
                        }
                      },
                      {
                        "pk": {
                          "S": "batch-f5766c99f86bc1c7240023854bee30d4"
                        },
                        "n": {
                          "N": "3"
                        },
                        "sk": {
                          "S": "03"
                        }
                      },
                      {
                        "pk": {
                          "S": "batch-f5766c99f86bc1c7240023854bee30d4"
                        },
                        "n": {
                          "N": "21"
                        },
                        "sk": {
                          "S": "21"
                        }
                      },
                      {
                        "pk": {
                          "S": "batch-f5766c99f86bc1c7240023854bee30d4"
                        },
                        "n": {
                          "N": "22"
                        },
                        "sk": {
                          "S": "22"
                        }
                      },
                      {
                        "pk": {
                          "S": "batch-f5766c99f86bc1c7240023854bee30d4"
                        },
                        "n": {
                          "N": "24"
                        },
                        "sk": {
                          "S": "24"
                        }
                      },
                      {
                        "pk": {
                          "S": "batch-f5766c99f86bc1c7240023854bee30d4"
                        },
                        "n": {
                          "N": "8"
                        },
                        "sk": {
                          "S": "08"
                        }
                      },
                      {
                        "pk": {
                          "S": "batch-f5766c99f86bc1c7240023854bee30d4"
                        },
                        "n": {
                          "N": "0"
                        },
                        "sk": {
                          "S": "00"
                        }
                      },
                      {
                        "pk": {
                          "S": "batch-f5766c99f86bc1c7240023854bee30d4"
                        },
                        "n": {
                          "N": "20"
                        },
                        "sk": {
                          "S": "20"
                        }
                      },
                      {
                        "pk": {
                          "S": "batch-f5766c99f86bc1c7240023854bee30d4"
                        },
                        "n": {
                          "N": "19"
                        },
                        "sk": {
                          "S": "19"
                        }
                      },
                      {
                        "pk": {
                          "S": "batch-f5766c99f86bc1c7240023854bee30d4"
                        },
                        "n": {
                          "N": "5"
                        },
                        "sk": {
                          "S": "05"
                        }
                      },
                      {
                        "pk": {
                          "S": "batch-f5766c99f86bc1c7240023854bee30d4"
                        },
                        "n": {
                          "N": "18"
                        },
                        "sk": {
                          "S": "18"
                        }
                      },
                      {
                        "pk": {
                          "S": "batch-f5766c99f86bc1c7240023854bee30d4"
                        },
                        "n": {
                          "N": "14"
                        },
                        "sk": {
                          "S": "14"
                        }
                      },
                      {
                        "pk": {
                          "S": "batch-f5766c99f86bc1c7240023854bee30d4"
                        },
                        "n": {
                          "N": "6"
                        },
                        "sk": {
                          "S": "06"
                        }
                      },
                      {
                        "pk": {
                          "S": "batch-f5766c99f86bc1c7240023854bee30d4"
                        },
                        "n": {
                          "N": "11"
                        },
                        "sk": {
                          "S": "11"
                        }
                      },
                      {
                        "pk": {
                          "S": "batch-f5766c99f86bc1c7240023854bee30d4"
                        },
                        "n": {
                          "N": "7"
                        },
                        "sk": {
                          "S": "07"
                        }
                      },
                      {
                        "pk": {
                          "S": "batch-f5766c99f86bc1c7240023854bee30d4"
                        },
                        "n": {
                          "N": "13"
                        },
                        "sk": {
                          "S": "13"
                        }
                      },
                      {
                        "pk": {
                          "S": "batch-f5766c99f86bc1c7240023854bee30d4"
                        },
                        "n": {
                          "N": "16"
                        },
                        "sk": {
                          "S": "16"
                        }
                      },
                      {
                        "pk": {
                          "S": "batch-f5766c99f86bc1c7240023854bee30d4"
                        },
                        "n": {
                          "N": "15"
                        },
                        "sk": {
                          "S": "15"
                        }
                      },
                      {
                        "pk": {
                          "S": "batch-f5766c99f86bc1c7240023854bee30d4"
                        },
                        "n": {
                          "N": "12"
                        },
                        "sk": {
                          "S": "12"
                        }
                      },
                      {
                        "pk": {
                          "S": "batch-f5766c99f86bc1c7240023854bee30d4"
                        },
                        "n": {
                          "N": "9"
                        },
                        "sk": {
                          "S": "09"
                        }
                      },
                      {
                        "pk": {
                          "S": "batch-f5766c99f86bc1c7240023854bee30d4"
                        },
                        "n": {
                          "N": "2"
                        },
                        "sk": {
                          "S": "02"
                        }
                      },
                      {
                        "pk": {
                          "S": "batch-f5766c99f86bc1c7240023854bee30d4"
                        },
                        "n": {
                          "N": "10"
                        },
                        "sk": {
                          "S": "10"
                        }
                      },
                      {
                        "pk": {
                          "S": "batch-f5766c99f86bc1c7240023854bee30d4"
                        },
                        "n": {
                          "N": "4"
                        },
                        "sk": {
                          "S": "04"
                        }
                      }
                    ]
                  },
                  "UnprocessedKeys": {}
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "97",
                "Connection": "keep-alive",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "1160272716",
            },
            body=cleandoc(
                r"""
                {
                  "Responses": {
                    "aws-sdk-python-integ-49e434ec7e6cadce": []
                  },
                  "UnprocessedKeys": {}
                }
                """
            ),
        )
    )
