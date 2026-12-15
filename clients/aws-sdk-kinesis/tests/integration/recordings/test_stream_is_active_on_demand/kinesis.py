# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("DescribeStreamSummary")
        .times(1)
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
    )
