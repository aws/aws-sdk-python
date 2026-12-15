# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("CreateStream")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-id-2": "RECORDED-HOST-ID",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "0",
                "connection": "keep-alive",
            },
            body=b"",
        )
    )
    (
        controller.expect_operation("DescribeStreamSummary")
        .times(5)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-id-2": "RECORDED-HOST-ID",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "645",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "StreamDescriptionSummary": {
                    "ChannelCount": 0,
                    "ConsumerCount": 0,
                    "EncryptionType": "NONE",
                    "EnhancedMonitoring": [
                      {
                        "ShardLevelMetrics": []
                      }
                    ],
                    "MaxRecordSizeInKiB": 1024,
                    "QueueCount": 0,
                    "RecordDistributionStrategy": "USER_PARTITION_KEY",
                    "RetentionPeriodHours": 24,
                    "StreamARN": "arn:aws:kinesis:us-west-2:123456789012:stream/aws-sdk-python-integ-f62c90edc9947285",
                    "StreamCreationTimestamp": 1796747374.0,
                    "StreamModeDetails": {
                      "StreamMode": "ON_DEMAND"
                    },
                    "StreamName": "aws-sdk-python-integ-f62c90edc9947285",
                    "StreamStatus": "CREATING"
                  }
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-id-2": "RECORDED-HOST-ID",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "645",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "StreamDescriptionSummary": {
                    "ChannelCount": 0,
                    "ConsumerCount": 0,
                    "EncryptionType": "NONE",
                    "EnhancedMonitoring": [
                      {
                        "ShardLevelMetrics": []
                      }
                    ],
                    "MaxRecordSizeInKiB": 1024,
                    "QueueCount": 0,
                    "RecordDistributionStrategy": "USER_PARTITION_KEY",
                    "RetentionPeriodHours": 24,
                    "StreamARN": "arn:aws:kinesis:us-west-2:123456789012:stream/aws-sdk-python-integ-f62c90edc9947285",
                    "StreamCreationTimestamp": 1796747374.0,
                    "StreamModeDetails": {
                      "StreamMode": "ON_DEMAND"
                    },
                    "StreamName": "aws-sdk-python-integ-f62c90edc9947285",
                    "StreamStatus": "CREATING"
                  }
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-id-2": "RECORDED-HOST-ID",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "668",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "StreamDescriptionSummary": {
                    "ChannelCount": 0,
                    "ConsumerCount": 0,
                    "EncryptionType": "NONE",
                    "EnhancedMonitoring": [
                      {
                        "ShardLevelMetrics": []
                      }
                    ],
                    "MaxRecordSizeInKiB": 1024,
                    "OpenShardCount": 4,
                    "QueueCount": 0,
                    "RecordDistributionStrategy": "USER_PARTITION_KEY",
                    "RetentionPeriodHours": 24,
                    "StreamARN": "arn:aws:kinesis:us-west-2:123456789012:stream/aws-sdk-python-integ-f62c90edc9947285",
                    "StreamCreationTimestamp": 1796747374.0,
                    "StreamModeDetails": {
                      "StreamMode": "ON_DEMAND"
                    },
                    "StreamName": "aws-sdk-python-integ-f62c90edc9947285",
                    "StreamStatus": "ACTIVE"
                  }
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-id-2": "RECORDED-HOST-ID",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "645",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "StreamDescriptionSummary": {
                    "ChannelCount": 0,
                    "ConsumerCount": 0,
                    "EncryptionType": "NONE",
                    "EnhancedMonitoring": [
                      {
                        "ShardLevelMetrics": []
                      }
                    ],
                    "MaxRecordSizeInKiB": 1024,
                    "QueueCount": 0,
                    "RecordDistributionStrategy": "USER_PARTITION_KEY",
                    "RetentionPeriodHours": 24,
                    "StreamARN": "arn:aws:kinesis:us-west-2:123456789012:stream/aws-sdk-python-integ-f62c90edc9947285",
                    "StreamCreationTimestamp": 1796747374.0,
                    "StreamModeDetails": {
                      "StreamMode": "ON_DEMAND"
                    },
                    "StreamName": "aws-sdk-python-integ-f62c90edc9947285",
                    "StreamStatus": "DELETING"
                  }
                }
                """
            ),
        )
        .respond_with(
            status_code=400,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-id-2": "RECORDED-HOST-ID",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "142",
                "Connection": "close",
            },
            body=cleandoc(
                r"""
                {
                  "__type": "ResourceNotFoundException",
                  "message": "Stream aws-sdk-python-integ-f62c90edc9947285 under account 123456789012 not found."
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("ListShards")
        .times(2)
        .respond_with(
            status_code=400,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-id-2": "RECORDED-HOST-ID",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "178",
                "Connection": "close",
            },
            body=cleandoc(
                r"""
                {
                  "__type": "ResourceInUseException",
                  "message": "Stream aws-sdk-python-integ-f62c90edc9947285 under account 123456789012 not ACTIVE or UPDATING, instead in state CREATING"
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-id-2": "RECORDED-HOST-ID",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "1404",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "Shards": [
                    {
                      "HashKeyRange": {
                        "EndingHashKey": "85070591730234615865843651857942052863",
                        "StartingHashKey": "0"
                      },
                      "SequenceNumberRange": {
                        "StartingSequenceNumber": "49680958192617255790547841872153535675164437683386712066"
                      },
                      "ShardId": "shardId-111122223333"
                    },
                    {
                      "HashKeyRange": {
                        "EndingHashKey": "170141183460469231731687303715884105727",
                        "StartingHashKey": "85070591730234615865843651857942052864"
                      },
                      "SequenceNumberRange": {
                        "StartingSequenceNumber": "49680958192639556535746372495295071393437086044892692498"
                      },
                      "ShardId": "shardId-444455556666"
                    },
                    {
                      "HashKeyRange": {
                        "EndingHashKey": "255211775190703847597530955573826158591",
                        "StartingHashKey": "170141183460469231731687303715884105728"
                      },
                      "SequenceNumberRange": {
                        "StartingSequenceNumber": "49680958192661857280944903118436607111709734406398672930"
                      },
                      "ShardId": "shardId-777788889999"
                    },
                    {
                      "HashKeyRange": {
                        "EndingHashKey": "340282366920938463463374607431768211455",
                        "StartingHashKey": "255211775190703847597530955573826158592"
                      },
                      "SequenceNumberRange": {
                        "StartingSequenceNumber": "49680958192684158026143433741578142829982382767904653362"
                      },
                      "ShardId": "shardId-000000000000"
                    }
                  ]
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("DeleteStream")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-id-2": "RECORDED-HOST-ID",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "0",
                "connection": "keep-alive",
            },
            body=b"",
        )
    )
