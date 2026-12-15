# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("CreateTable")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "1063",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "1466706126",
            },
            body=cleandoc(
                r"""
                {
                  "TableDescription": {
                    "AttributeDefinitions": [
                      {
                        "AttributeName": "pk",
                        "AttributeType": "S"
                      },
                      {
                        "AttributeName": "sk",
                        "AttributeType": "S"
                      }
                    ],
                    "BillingModeSummary": {
                      "BillingMode": "PAY_PER_REQUEST"
                    },
                    "CreationDateTime": 1796747275.608,
                    "DeletionProtectionEnabled": false,
                    "ItemCount": 0,
                    "KeySchema": [
                      {
                        "AttributeName": "pk",
                        "KeyType": "HASH"
                      },
                      {
                        "AttributeName": "sk",
                        "KeyType": "RANGE"
                      }
                    ],
                    "ProvisionedThroughput": {
                      "NumberOfDecreasesToday": 0,
                      "ReadCapacityUnits": 0,
                      "WriteCapacityUnits": 0
                    },
                    "TableArn": "arn:aws:dynamodb:us-west-2:123456789012:table/aws-sdk-python-integ-49e434ec7e6cadce",
                    "TableId": "00000000-0000-4000-8000-000000000001",
                    "TableName": "aws-sdk-python-integ-49e434ec7e6cadce",
                    "TableSizeBytes": 0,
                    "TableStatus": "CREATING",
                    "TableThroughputModeSummary": {
                      "TableThroughputMode": "PAY_PER_REQUEST"
                    }
                  }
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("DescribeTable")
        .times(5)
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "1052",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "3198058266",
            },
            body=cleandoc(
                r"""
                {
                  "Table": {
                    "AttributeDefinitions": [
                      {
                        "AttributeName": "pk",
                        "AttributeType": "S"
                      },
                      {
                        "AttributeName": "sk",
                        "AttributeType": "S"
                      }
                    ],
                    "BillingModeSummary": {
                      "BillingMode": "PAY_PER_REQUEST"
                    },
                    "CreationDateTime": 1796747275.608,
                    "DeletionProtectionEnabled": false,
                    "ItemCount": 0,
                    "KeySchema": [
                      {
                        "AttributeName": "pk",
                        "KeyType": "HASH"
                      },
                      {
                        "AttributeName": "sk",
                        "KeyType": "RANGE"
                      }
                    ],
                    "ProvisionedThroughput": {
                      "NumberOfDecreasesToday": 0,
                      "ReadCapacityUnits": 0,
                      "WriteCapacityUnits": 0
                    },
                    "TableArn": "arn:aws:dynamodb:us-west-2:123456789012:table/aws-sdk-python-integ-49e434ec7e6cadce",
                    "TableId": "00000000-0000-4000-8000-000000000001",
                    "TableName": "aws-sdk-python-integ-49e434ec7e6cadce",
                    "TableSizeBytes": 0,
                    "TableStatus": "CREATING",
                    "TableThroughputModeSummary": {
                      "TableThroughputMode": "PAY_PER_REQUEST"
                    }
                  }
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "1052",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "3198058266",
            },
            body=cleandoc(
                r"""
                {
                  "Table": {
                    "AttributeDefinitions": [
                      {
                        "AttributeName": "pk",
                        "AttributeType": "S"
                      },
                      {
                        "AttributeName": "sk",
                        "AttributeType": "S"
                      }
                    ],
                    "BillingModeSummary": {
                      "BillingMode": "PAY_PER_REQUEST"
                    },
                    "CreationDateTime": 1796747275.608,
                    "DeletionProtectionEnabled": false,
                    "ItemCount": 0,
                    "KeySchema": [
                      {
                        "AttributeName": "pk",
                        "KeyType": "HASH"
                      },
                      {
                        "AttributeName": "sk",
                        "KeyType": "RANGE"
                      }
                    ],
                    "ProvisionedThroughput": {
                      "NumberOfDecreasesToday": 0,
                      "ReadCapacityUnits": 0,
                      "WriteCapacityUnits": 0
                    },
                    "TableArn": "arn:aws:dynamodb:us-west-2:123456789012:table/aws-sdk-python-integ-49e434ec7e6cadce",
                    "TableId": "00000000-0000-4000-8000-000000000001",
                    "TableName": "aws-sdk-python-integ-49e434ec7e6cadce",
                    "TableSizeBytes": 0,
                    "TableStatus": "CREATING",
                    "TableThroughputModeSummary": {
                      "TableThroughputMode": "PAY_PER_REQUEST"
                    }
                  }
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "1052",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "3198058266",
            },
            body=cleandoc(
                r"""
                {
                  "Table": {
                    "AttributeDefinitions": [
                      {
                        "AttributeName": "pk",
                        "AttributeType": "S"
                      },
                      {
                        "AttributeName": "sk",
                        "AttributeType": "S"
                      }
                    ],
                    "BillingModeSummary": {
                      "BillingMode": "PAY_PER_REQUEST"
                    },
                    "CreationDateTime": 1796747275.608,
                    "DeletionProtectionEnabled": false,
                    "ItemCount": 0,
                    "KeySchema": [
                      {
                        "AttributeName": "pk",
                        "KeyType": "HASH"
                      },
                      {
                        "AttributeName": "sk",
                        "KeyType": "RANGE"
                      }
                    ],
                    "ProvisionedThroughput": {
                      "NumberOfDecreasesToday": 0,
                      "ReadCapacityUnits": 0,
                      "WriteCapacityUnits": 0
                    },
                    "TableArn": "arn:aws:dynamodb:us-west-2:123456789012:table/aws-sdk-python-integ-49e434ec7e6cadce",
                    "TableId": "00000000-0000-4000-8000-000000000001",
                    "TableName": "aws-sdk-python-integ-49e434ec7e6cadce",
                    "TableSizeBytes": 0,
                    "TableStatus": "CREATING",
                    "TableThroughputModeSummary": {
                      "TableThroughputMode": "PAY_PER_REQUEST"
                    }
                  }
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "1052",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "3198058266",
            },
            body=cleandoc(
                r"""
                {
                  "Table": {
                    "AttributeDefinitions": [
                      {
                        "AttributeName": "pk",
                        "AttributeType": "S"
                      },
                      {
                        "AttributeName": "sk",
                        "AttributeType": "S"
                      }
                    ],
                    "BillingModeSummary": {
                      "BillingMode": "PAY_PER_REQUEST"
                    },
                    "CreationDateTime": 1796747275.608,
                    "DeletionProtectionEnabled": false,
                    "ItemCount": 0,
                    "KeySchema": [
                      {
                        "AttributeName": "pk",
                        "KeyType": "HASH"
                      },
                      {
                        "AttributeName": "sk",
                        "KeyType": "RANGE"
                      }
                    ],
                    "ProvisionedThroughput": {
                      "NumberOfDecreasesToday": 0,
                      "ReadCapacityUnits": 0,
                      "WriteCapacityUnits": 0
                    },
                    "TableArn": "arn:aws:dynamodb:us-west-2:123456789012:table/aws-sdk-python-integ-49e434ec7e6cadce",
                    "TableId": "00000000-0000-4000-8000-000000000001",
                    "TableName": "aws-sdk-python-integ-49e434ec7e6cadce",
                    "TableSizeBytes": 0,
                    "TableStatus": "CREATING",
                    "TableThroughputModeSummary": {
                      "TableThroughputMode": "PAY_PER_REQUEST"
                    }
                  }
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "1294",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "875781082",
            },
            body=cleandoc(
                r"""
                {
                  "Table": {
                    "AttributeDefinitions": [
                      {
                        "AttributeName": "pk",
                        "AttributeType": "S"
                      },
                      {
                        "AttributeName": "sk",
                        "AttributeType": "S"
                      }
                    ],
                    "BillingModeSummary": {
                      "BillingMode": "PAY_PER_REQUEST",
                      "LastUpdateToPayPerRequestDateTime": 1796747275.608
                    },
                    "CreationDateTime": 1796747275.608,
                    "DeletionProtectionEnabled": false,
                    "ItemCount": 0,
                    "KeySchema": [
                      {
                        "AttributeName": "pk",
                        "KeyType": "HASH"
                      },
                      {
                        "AttributeName": "sk",
                        "KeyType": "RANGE"
                      }
                    ],
                    "ProvisionedThroughput": {
                      "NumberOfDecreasesToday": 0,
                      "ReadCapacityUnits": 0,
                      "WriteCapacityUnits": 0
                    },
                    "TableArn": "arn:aws:dynamodb:us-west-2:123456789012:table/aws-sdk-python-integ-49e434ec7e6cadce",
                    "TableId": "00000000-0000-4000-8000-000000000001",
                    "TableName": "aws-sdk-python-integ-49e434ec7e6cadce",
                    "TableSizeBytes": 0,
                    "TableStatus": "ACTIVE",
                    "TableThroughputModeSummary": {
                      "LastUpdateToPayPerRequestDateTime": 1796747275.608,
                      "TableThroughputMode": "PAY_PER_REQUEST"
                    },
                    "WarmThroughput": {
                      "ReadUnitsPerSecond": 12000,
                      "Status": "ACTIVE",
                      "WriteUnitsPerSecond": 4000
                    }
                  }
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("DeleteTable")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "777",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "914776898",
            },
            body=cleandoc(
                r"""
                {
                  "TableDescription": {
                    "BillingModeSummary": {
                      "BillingMode": "PAY_PER_REQUEST",
                      "LastUpdateToPayPerRequestDateTime": 1796747275.608
                    },
                    "DeletionProtectionEnabled": false,
                    "ItemCount": 0,
                    "ProvisionedThroughput": {
                      "NumberOfDecreasesToday": 0,
                      "ReadCapacityUnits": 0,
                      "WriteCapacityUnits": 0
                    },
                    "TableArn": "arn:aws:dynamodb:us-west-2:123456789012:table/aws-sdk-python-integ-49e434ec7e6cadce",
                    "TableId": "00000000-0000-4000-8000-000000000001",
                    "TableName": "aws-sdk-python-integ-49e434ec7e6cadce",
                    "TableSizeBytes": 0,
                    "TableStatus": "DELETING",
                    "TableThroughputModeSummary": {
                      "LastUpdateToPayPerRequestDateTime": 1796747275.608,
                      "TableThroughputMode": "PAY_PER_REQUEST"
                    }
                  }
                }
                """
            ),
        )
    )
