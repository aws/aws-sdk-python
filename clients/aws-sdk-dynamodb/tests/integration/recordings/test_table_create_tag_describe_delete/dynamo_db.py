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
                "x-amz-crc32": "446523289",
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
                    "CreationDateTime": 1796747325.897,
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
                    "TableArn": "arn:aws:dynamodb:us-west-2:123456789012:table/aws-sdk-python-integ-e385ffac1991face",
                    "TableId": "00000000-0000-4000-8000-000000000001",
                    "TableName": "aws-sdk-python-integ-e385ffac1991face",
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
        .times(11)
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "1052",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "4084150349",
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
                    "CreationDateTime": 1796747325.897,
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
                    "TableArn": "arn:aws:dynamodb:us-west-2:123456789012:table/aws-sdk-python-integ-e385ffac1991face",
                    "TableId": "00000000-0000-4000-8000-000000000001",
                    "TableName": "aws-sdk-python-integ-e385ffac1991face",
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
                "x-amz-crc32": "4084150349",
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
                    "CreationDateTime": 1796747325.897,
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
                    "TableArn": "arn:aws:dynamodb:us-west-2:123456789012:table/aws-sdk-python-integ-e385ffac1991face",
                    "TableId": "00000000-0000-4000-8000-000000000001",
                    "TableName": "aws-sdk-python-integ-e385ffac1991face",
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
                "x-amz-crc32": "4084150349",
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
                    "CreationDateTime": 1796747325.897,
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
                    "TableArn": "arn:aws:dynamodb:us-west-2:123456789012:table/aws-sdk-python-integ-e385ffac1991face",
                    "TableId": "00000000-0000-4000-8000-000000000001",
                    "TableName": "aws-sdk-python-integ-e385ffac1991face",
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
                "x-amz-crc32": "4084150349",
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
                    "CreationDateTime": 1796747325.897,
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
                    "TableArn": "arn:aws:dynamodb:us-west-2:123456789012:table/aws-sdk-python-integ-e385ffac1991face",
                    "TableId": "00000000-0000-4000-8000-000000000001",
                    "TableName": "aws-sdk-python-integ-e385ffac1991face",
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
                "x-amz-crc32": "3993852701",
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
                      "LastUpdateToPayPerRequestDateTime": 1796747325.897
                    },
                    "CreationDateTime": 1796747325.897,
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
                    "TableArn": "arn:aws:dynamodb:us-west-2:123456789012:table/aws-sdk-python-integ-e385ffac1991face",
                    "TableId": "00000000-0000-4000-8000-000000000001",
                    "TableName": "aws-sdk-python-integ-e385ffac1991face",
                    "TableSizeBytes": 0,
                    "TableStatus": "ACTIVE",
                    "TableThroughputModeSummary": {
                      "LastUpdateToPayPerRequestDateTime": 1796747325.897,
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
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "1294",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "3993852701",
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
                      "LastUpdateToPayPerRequestDateTime": 1796747325.897
                    },
                    "CreationDateTime": 1796747325.897,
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
                    "TableArn": "arn:aws:dynamodb:us-west-2:123456789012:table/aws-sdk-python-integ-e385ffac1991face",
                    "TableId": "00000000-0000-4000-8000-000000000001",
                    "TableName": "aws-sdk-python-integ-e385ffac1991face",
                    "TableSizeBytes": 0,
                    "TableStatus": "ACTIVE",
                    "TableThroughputModeSummary": {
                      "LastUpdateToPayPerRequestDateTime": 1796747325.897,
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
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "766",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "3674683920",
            },
            body=cleandoc(
                r"""
                {
                  "Table": {
                    "BillingModeSummary": {
                      "BillingMode": "PAY_PER_REQUEST",
                      "LastUpdateToPayPerRequestDateTime": 1796747325.897
                    },
                    "DeletionProtectionEnabled": false,
                    "ItemCount": 0,
                    "ProvisionedThroughput": {
                      "NumberOfDecreasesToday": 0,
                      "ReadCapacityUnits": 0,
                      "WriteCapacityUnits": 0
                    },
                    "TableArn": "arn:aws:dynamodb:us-west-2:123456789012:table/aws-sdk-python-integ-e385ffac1991face",
                    "TableId": "00000000-0000-4000-8000-000000000001",
                    "TableName": "aws-sdk-python-integ-e385ffac1991face",
                    "TableSizeBytes": 0,
                    "TableStatus": "DELETING",
                    "TableThroughputModeSummary": {
                      "LastUpdateToPayPerRequestDateTime": 1796747325.897,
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
                "Content-Length": "766",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "3674683920",
            },
            body=cleandoc(
                r"""
                {
                  "Table": {
                    "BillingModeSummary": {
                      "BillingMode": "PAY_PER_REQUEST",
                      "LastUpdateToPayPerRequestDateTime": 1796747325.897
                    },
                    "DeletionProtectionEnabled": false,
                    "ItemCount": 0,
                    "ProvisionedThroughput": {
                      "NumberOfDecreasesToday": 0,
                      "ReadCapacityUnits": 0,
                      "WriteCapacityUnits": 0
                    },
                    "TableArn": "arn:aws:dynamodb:us-west-2:123456789012:table/aws-sdk-python-integ-e385ffac1991face",
                    "TableId": "00000000-0000-4000-8000-000000000001",
                    "TableName": "aws-sdk-python-integ-e385ffac1991face",
                    "TableSizeBytes": 0,
                    "TableStatus": "DELETING",
                    "TableThroughputModeSummary": {
                      "LastUpdateToPayPerRequestDateTime": 1796747325.897,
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
                "Content-Length": "766",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "3674683920",
            },
            body=cleandoc(
                r"""
                {
                  "Table": {
                    "BillingModeSummary": {
                      "BillingMode": "PAY_PER_REQUEST",
                      "LastUpdateToPayPerRequestDateTime": 1796747325.897
                    },
                    "DeletionProtectionEnabled": false,
                    "ItemCount": 0,
                    "ProvisionedThroughput": {
                      "NumberOfDecreasesToday": 0,
                      "ReadCapacityUnits": 0,
                      "WriteCapacityUnits": 0
                    },
                    "TableArn": "arn:aws:dynamodb:us-west-2:123456789012:table/aws-sdk-python-integ-e385ffac1991face",
                    "TableId": "00000000-0000-4000-8000-000000000001",
                    "TableName": "aws-sdk-python-integ-e385ffac1991face",
                    "TableSizeBytes": 0,
                    "TableStatus": "DELETING",
                    "TableThroughputModeSummary": {
                      "LastUpdateToPayPerRequestDateTime": 1796747325.897,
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
                "Content-Length": "766",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "3674683920",
            },
            body=cleandoc(
                r"""
                {
                  "Table": {
                    "BillingModeSummary": {
                      "BillingMode": "PAY_PER_REQUEST",
                      "LastUpdateToPayPerRequestDateTime": 1796747325.897
                    },
                    "DeletionProtectionEnabled": false,
                    "ItemCount": 0,
                    "ProvisionedThroughput": {
                      "NumberOfDecreasesToday": 0,
                      "ReadCapacityUnits": 0,
                      "WriteCapacityUnits": 0
                    },
                    "TableArn": "arn:aws:dynamodb:us-west-2:123456789012:table/aws-sdk-python-integ-e385ffac1991face",
                    "TableId": "00000000-0000-4000-8000-000000000001",
                    "TableName": "aws-sdk-python-integ-e385ffac1991face",
                    "TableSizeBytes": 0,
                    "TableStatus": "DELETING",
                    "TableThroughputModeSummary": {
                      "LastUpdateToPayPerRequestDateTime": 1796747325.897,
                      "TableThroughputMode": "PAY_PER_REQUEST"
                    }
                  }
                }
                """
            ),
        )
        .respond_with(
            status_code=400,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "177",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "1447596678",
            },
            body=cleandoc(
                r"""
                {
                  "__type": "com.amazonaws.dynamodb.v20120810#ResourceNotFoundException",
                  "message": "Requested resource not found: Table: aws-sdk-python-integ-e385ffac1991face not found"
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("TagResource")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "0",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
            },
            body=b"",
        )
    )
    (
        controller.expect_operation("ListTagsOfResource")
        .times(2)
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "82",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "2772031127",
            },
            body=cleandoc(
                r"""
                {
                  "Tags": [
                    {
                      "Key": "Purpose",
                      "Value": "IntegTest"
                    }
                  ]
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "138",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "2370069475",
            },
            body=cleandoc(
                r"""
                {
                  "Tags": [
                    {
                      "Key": "Extra",
                      "Value": "yes"
                    },
                    {
                      "Key": "Purpose",
                      "Value": "IntegTest"
                    }
                  ]
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("DeleteTable")
        .times(2)
        .respond_with(
            status_code=400,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "209",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "3726924325",
            },
            body=cleandoc(
                r"""
                {
                  "__type": "com.amazonaws.dynamodb.v20120810#ResourceInUseException",
                  "message": "Attempt to change a resource which is still in use: Table tags are being updated: aws-sdk-python-integ-e385ffac1991face"
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "777",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "3901351367",
            },
            body=cleandoc(
                r"""
                {
                  "TableDescription": {
                    "BillingModeSummary": {
                      "BillingMode": "PAY_PER_REQUEST",
                      "LastUpdateToPayPerRequestDateTime": 1796747325.897
                    },
                    "DeletionProtectionEnabled": false,
                    "ItemCount": 0,
                    "ProvisionedThroughput": {
                      "NumberOfDecreasesToday": 0,
                      "ReadCapacityUnits": 0,
                      "WriteCapacityUnits": 0
                    },
                    "TableArn": "arn:aws:dynamodb:us-west-2:123456789012:table/aws-sdk-python-integ-e385ffac1991face",
                    "TableId": "00000000-0000-4000-8000-000000000001",
                    "TableName": "aws-sdk-python-integ-e385ffac1991face",
                    "TableSizeBytes": 0,
                    "TableStatus": "DELETING",
                    "TableThroughputModeSummary": {
                      "LastUpdateToPayPerRequestDateTime": 1796747325.897,
                      "TableThroughputMode": "PAY_PER_REQUEST"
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
            status_code=400,
            headers={
                "Server": "Server",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "121",
                "Connection": "keep-alive",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
                "x-amz-crc32": "3103734482",
            },
            body=cleandoc(
                r"""
                {
                  "__type": "com.amazonaws.dynamodb.v20120810#ResourceNotFoundException",
                  "message": "Requested resource not found"
                }
                """
            ),
        )
    )
