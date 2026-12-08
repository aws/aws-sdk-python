# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("PutRecord")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "x-amz-id-2": "RECORDED-HOST-ID",
                "Content-Type": "application/x-amz-json-1.1",
                "Content-Length": "119",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "SequenceNumber": "49680958192684158026149051848791338768901111421100621874",
                  "ShardId": "shardId-123456789012"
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
                  "ShardIterator": "AAAAAAAAAAFLolkZMykvlGh4rwicE1zYL5UJb6daKCDubccyD0lyoX3O5voDaB4vFqUqFNKVG85L1smjBnfTfpWj9GTQywpqzAyiwQ+z9ZuZBAS2M2u/zD7r5oHvt9VXLsfNGPNJBuI42W9MVbr/wQDMLj2YjmGwS0l3o+eeGuiLkrEzQxBdU0bBOXBldWz0c7nDLgcppS4uyoGLM2OYuwo+rdTLEdUnoJp57c0DGtWteRKsRz1WDkjqtIg9s4fOLal60Dd2GakimLIH3FRlWiAPF/ToV5Qo"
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
                "Content-Length": "934",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "MillisBehindLatest": 0,
                  "NextShardIterator": "AAAAAAAAAAETmYfSzLSIvrsP2joB38ZKvOrX2/DVF1L88pQqBPRLskiHAVKCQXWNZsNcNrgYGHXMK9DRErnJ0BbiEcPBz4moXtrK2pj2JW1YPqWF5KU6sNCVQc4BRJFS+dWtN12kplNxYD5QEQfB2BukJGA/djO778wOKtYOX0zDgSqRmCCrVsRHOB3LHhd0fSP/QGQdCQnnlMQJV6/Tbwuw2YyY0P1IEEEAgKcDpQVsIGqftu6HvIMo1EbJ/4kgVwY86ckzE3UyaA1E5ws9s7+IcKEmdMoT",
                  "Records": [
                    {
                      "ApproximateArrivalTimestamp": 1796747382.82,
                      "Data": "AAECAwQFBgcICQoLDA0ODxAREhMUFRYXGBkaGxwdHh8gISIjJCUmJygpKissLS4vMDEyMzQ1Njc4OTo7PD0+P0BBQkNERUZHSElKS0xNTk9QUVJTVFVWV1hZWltcXV5fYGFiY2RlZmdoaWprbG1ub3BxcnN0dXZ3eHl6e3x9fn+AgYKDhIWGh4iJiouMjY6PkJGSk5SVlpeYmZqbnJ2en6ChoqOkpaanqKmqq6ytrq+wsbKztLW2t7i5uru8vb6/wMHCw8TFxsfIycrLzM3Oz9DR0tPU1dbX2Nna29zd3t/g4eLj5OXm5+jp6uvs7e7v8PHy8/T19vf4+fr7/P3+/w==",
                      "PartitionKey": "pk-b38ec8a4feec417c216d43eced2450a7",
                      "SequenceNumber": "49680958192684158026149051848791338768901111421100621874"
                    }
                  ]
                }
                """
            ),
        )
    )
