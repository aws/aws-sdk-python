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
        controller.expect_operation("Scan")
        .times(8)
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "627",
                "Connection": "keep-alive",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "2091251634",
            },
            body=cleandoc(
                r"""
                {
                  "Count": 3,
                  "Items": [
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-24"
                      },
                      "sk": {
                        "S": "item-24"
                      }
                    },
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-10"
                      },
                      "sk": {
                        "S": "item-10"
                      }
                    },
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-16"
                      },
                      "sk": {
                        "S": "item-16"
                      }
                    }
                  ],
                  "LastEvaluatedKey": {
                    "pk": {
                      "S": "scan-191a83c19d2f804ddc1a1c7c1f4e4f21-item-07"
                    },
                    "sk": {
                      "S": "item-07"
                    }
                  },
                  "ScannedCount": 10
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "1053",
                "Connection": "keep-alive",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "4066571150",
            },
            body=cleandoc(
                r"""
                {
                  "Count": 6,
                  "Items": [
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-18"
                      },
                      "sk": {
                        "S": "item-18"
                      }
                    },
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-06"
                      },
                      "sk": {
                        "S": "item-06"
                      }
                    },
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-00"
                      },
                      "sk": {
                        "S": "item-00"
                      }
                    },
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-08"
                      },
                      "sk": {
                        "S": "item-08"
                      }
                    },
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-11"
                      },
                      "sk": {
                        "S": "item-11"
                      }
                    },
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-14"
                      },
                      "sk": {
                        "S": "item-14"
                      }
                    }
                  ],
                  "LastEvaluatedKey": {
                    "pk": {
                      "S": "scan-191a83c19d2f804ddc1a1c7c1f4e4f21-item-01"
                    },
                    "sk": {
                      "S": "item-01"
                    }
                  },
                  "ScannedCount": 10
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "627",
                "Connection": "keep-alive",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "3592807726",
            },
            body=cleandoc(
                r"""
                {
                  "Count": 3,
                  "Items": [
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-13"
                      },
                      "sk": {
                        "S": "item-13"
                      }
                    },
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-09"
                      },
                      "sk": {
                        "S": "item-09"
                      }
                    },
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-21"
                      },
                      "sk": {
                        "S": "item-21"
                      }
                    }
                  ],
                  "LastEvaluatedKey": {
                    "sk": {
                      "S": "item-21"
                    },
                    "pk": {
                      "S": "scan-2962d9046fe054985aaebb99e64900d1-item-21"
                    }
                  },
                  "ScannedCount": 10
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "336",
                "Connection": "keep-alive",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "3270446363",
            },
            body=cleandoc(
                r"""
                {
                  "Count": 1,
                  "Items": [
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-03"
                      },
                      "sk": {
                        "S": "item-03"
                      }
                    }
                  ],
                  "LastEvaluatedKey": {
                    "pk": {
                      "S": "query-c8979ce4ce0d6df85b756f11a3d370ba"
                    },
                    "sk": {
                      "S": "item-01"
                    }
                  },
                  "ScannedCount": 10
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "343",
                "Connection": "keep-alive",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "3797425079",
            },
            body=cleandoc(
                r"""
                {
                  "Count": 1,
                  "Items": [
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-22"
                      },
                      "sk": {
                        "S": "item-22"
                      }
                    }
                  ],
                  "LastEvaluatedKey": {
                    "pk": {
                      "S": "scan-191a83c19d2f804ddc1a1c7c1f4e4f21-item-14"
                    },
                    "sk": {
                      "S": "item-14"
                    }
                  },
                  "ScannedCount": 10
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "911",
                "Connection": "keep-alive",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "4223062962",
            },
            body=cleandoc(
                r"""
                {
                  "Count": 5,
                  "Items": [
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-26"
                      },
                      "sk": {
                        "S": "item-26"
                      }
                    },
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-27"
                      },
                      "sk": {
                        "S": "item-27"
                      }
                    },
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-12"
                      },
                      "sk": {
                        "S": "item-12"
                      }
                    },
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-04"
                      },
                      "sk": {
                        "S": "item-04"
                      }
                    },
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-23"
                      },
                      "sk": {
                        "S": "item-23"
                      }
                    }
                  ],
                  "LastEvaluatedKey": {
                    "sk": {
                      "S": "item-23"
                    },
                    "pk": {
                      "S": "scan-191a83c19d2f804ddc1a1c7c1f4e4f21-item-23"
                    }
                  },
                  "ScannedCount": 10
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "911",
                "Connection": "keep-alive",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "107344193",
            },
            body=cleandoc(
                r"""
                {
                  "Count": 5,
                  "Items": [
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-19"
                      },
                      "sk": {
                        "S": "item-19"
                      }
                    },
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-01"
                      },
                      "sk": {
                        "S": "item-01"
                      }
                    },
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-17"
                      },
                      "sk": {
                        "S": "item-17"
                      }
                    },
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-02"
                      },
                      "sk": {
                        "S": "item-02"
                      }
                    },
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-20"
                      },
                      "sk": {
                        "S": "item-20"
                      }
                    }
                  ],
                  "LastEvaluatedKey": {
                    "pk": {
                      "S": "scan-2962d9046fe054985aaebb99e64900d1-item-20"
                    },
                    "sk": {
                      "S": "item-20"
                    }
                  },
                  "ScannedCount": 10
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "906",
                "Connection": "keep-alive",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "1451280765",
            },
            body=cleandoc(
                r"""
                {
                  "Count": 6,
                  "Items": [
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-28"
                      },
                      "sk": {
                        "S": "item-28"
                      }
                    },
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-07"
                      },
                      "sk": {
                        "S": "item-07"
                      }
                    },
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-05"
                      },
                      "sk": {
                        "S": "item-05"
                      }
                    },
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-15"
                      },
                      "sk": {
                        "S": "item-15"
                      }
                    },
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-25"
                      },
                      "sk": {
                        "S": "item-25"
                      }
                    },
                    {
                      "pk": {
                        "S": "scan-2962d9046fe054985aaebb99e64900d1-item-29"
                      },
                      "sk": {
                        "S": "item-29"
                      }
                    }
                  ],
                  "ScannedCount": 8
                }
                """
            ),
        )
    )
