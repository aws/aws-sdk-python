# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("PutRecords")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-id-2": "RECORDED-HOST-ID",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "1417",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "FailedRecordCount": 0,
                  "Records": [
                    {
                      "SequenceNumber": "49680958192617255790553459980088460328393100022601744386",
                      "ShardId": "shardId-123456789012"
                    },
                    {
                      "SequenceNumber": "49680958192617255790553459980089669254212714651776450562",
                      "ShardId": "shardId-123456789012"
                    },
                    {
                      "SequenceNumber": "49680958192617255790553459980090878180032329280951156738",
                      "ShardId": "shardId-123456789012"
                    },
                    {
                      "SequenceNumber": "49680958192617255790553459980092087105851943910125862914",
                      "ShardId": "shardId-123456789012"
                    },
                    {
                      "SequenceNumber": "49680958192617255790553459980093296031671558539300569090",
                      "ShardId": "shardId-123456789012"
                    },
                    {
                      "SequenceNumber": "49680958192617255790553459980094504957491173168475275266",
                      "ShardId": "shardId-123456789012"
                    },
                    {
                      "SequenceNumber": "49680958192617255790553459980095713883310787797649981442",
                      "ShardId": "shardId-123456789012"
                    },
                    {
                      "SequenceNumber": "49680958192617255790553459980096922809130402426824687618",
                      "ShardId": "shardId-123456789012"
                    },
                    {
                      "SequenceNumber": "49680958192617255790553459980098131734950017055999393794",
                      "ShardId": "shardId-123456789012"
                    },
                    {
                      "SequenceNumber": "49680958192617255790553459980099340660769631685174099970",
                      "ShardId": "shardId-123456789012"
                    }
                  ]
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("GetShardIterator")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-id-2": "RECORDED-HOST-ID",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "313",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "ShardIterator": "AAAAAAAAAAGsuNA54aqCMQ4VQWURXgaY8GSdGT5BQl4Kp2/yVriPttFPG6JT566s8j2Q8uotrpFBnbvRvJHQuf33RRX4cCKvcV7/BCBNdMzu6hXV1J3jXWhn44mFkvvowQraK8LwEiJmDUQjUqA92JVm+E9VtzHaBgw0QP6yEOGf2U8wZYCACtegpi4f63ZeqQKh8QkNxl77FPtmQo3XioiKXltXKGX6NWnllZ0uWLqV3OHYS6I+VnCtQJJe67sBrRrlKlWa5r/MVy1gGmOWvubr0hmzXiHW"
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("GetRecords")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-id-2": "RECORDED-HOST-ID",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "2803",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "MillisBehindLatest": 0,
                  "NextShardIterator": "AAAAAAAAAAF8QwoC8JTTyNmWaDRJc3r8EAvnMnn4EHkREz5AzKmujnfLW7Iwhiodif07Ztce0dO/PVWYVkH4vbMGhPVaWMUe5nQcYieD8tTtsVI02dnTR/SWtmPy1nmZZecU5DfJDo2gKQFhLvxv24WVMB51bxKEgxE5tNDejpGGmhBYAE6XTHIm8sNegCShWTQbUOMm6eoXkrE6gJeqw1FSZIFhOEiglRfnCUH3YTg7U72jSBZITnRjyBGMhfb1W5eKN773TRNflBQFOi+GjepfwUOysBxJ",
                  "Records": [
                    {
                      "ApproximateArrivalTimestamp": 1796747383.603,
                      "Data": "cmVjb3JkLTAtAAD/",
                      "PartitionKey": "pk-a1fdff1a5577246a6cd4ec91f34b19d6",
                      "SequenceNumber": "49680958192617255790553459980088460328393100022601744386"
                    },
                    {
                      "ApproximateArrivalTimestamp": 1796747383.603,
                      "Data": "cmVjb3JkLTEtAQD/",
                      "PartitionKey": "pk-a1fdff1a5577246a6cd4ec91f34b19d6",
                      "SequenceNumber": "49680958192617255790553459980089669254212714651776450562"
                    },
                    {
                      "ApproximateArrivalTimestamp": 1796747383.603,
                      "Data": "cmVjb3JkLTItAgD/",
                      "PartitionKey": "pk-a1fdff1a5577246a6cd4ec91f34b19d6",
                      "SequenceNumber": "49680958192617255790553459980090878180032329280951156738"
                    },
                    {
                      "ApproximateArrivalTimestamp": 1796747383.603,
                      "Data": "cmVjb3JkLTMtAwD/",
                      "PartitionKey": "pk-a1fdff1a5577246a6cd4ec91f34b19d6",
                      "SequenceNumber": "49680958192617255790553459980092087105851943910125862914"
                    },
                    {
                      "ApproximateArrivalTimestamp": 1796747383.603,
                      "Data": "cmVjb3JkLTQtBAD/",
                      "PartitionKey": "pk-a1fdff1a5577246a6cd4ec91f34b19d6",
                      "SequenceNumber": "49680958192617255790553459980093296031671558539300569090"
                    },
                    {
                      "ApproximateArrivalTimestamp": 1796747383.603,
                      "Data": "cmVjb3JkLTUtBQD/",
                      "PartitionKey": "pk-a1fdff1a5577246a6cd4ec91f34b19d6",
                      "SequenceNumber": "49680958192617255790553459980094504957491173168475275266"
                    },
                    {
                      "ApproximateArrivalTimestamp": 1796747383.603,
                      "Data": "cmVjb3JkLTYtBgD/",
                      "PartitionKey": "pk-a1fdff1a5577246a6cd4ec91f34b19d6",
                      "SequenceNumber": "49680958192617255790553459980095713883310787797649981442"
                    },
                    {
                      "ApproximateArrivalTimestamp": 1796747383.603,
                      "Data": "cmVjb3JkLTctBwD/",
                      "PartitionKey": "pk-a1fdff1a5577246a6cd4ec91f34b19d6",
                      "SequenceNumber": "49680958192617255790553459980096922809130402426824687618"
                    },
                    {
                      "ApproximateArrivalTimestamp": 1796747383.603,
                      "Data": "cmVjb3JkLTgtCAD/",
                      "PartitionKey": "pk-a1fdff1a5577246a6cd4ec91f34b19d6",
                      "SequenceNumber": "49680958192617255790553459980098131734950017055999393794"
                    },
                    {
                      "ApproximateArrivalTimestamp": 1796747383.603,
                      "Data": "cmVjb3JkLTktCQD/",
                      "PartitionKey": "pk-a1fdff1a5577246a6cd4ec91f34b19d6",
                      "SequenceNumber": "49680958192617255790553459980099340660769631685174099970"
                    }
                  ]
                }
                """
            ),
        )
    )
