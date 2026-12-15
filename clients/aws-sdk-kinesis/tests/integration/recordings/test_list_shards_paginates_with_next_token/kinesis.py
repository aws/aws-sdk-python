# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("ListShards")
        .times(5)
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
                      "ShardId": "shardId-123456789012"
                    },
                    {
                      "HashKeyRange": {
                        "EndingHashKey": "170141183460469231731687303715884105727",
                        "StartingHashKey": "85070591730234615865843651857942052864"
                      },
                      "SequenceNumberRange": {
                        "StartingSequenceNumber": "49680958192639556535746372495295071393437086044892692498"
                      },
                      "ShardId": "shardId-111122223333"
                    },
                    {
                      "HashKeyRange": {
                        "EndingHashKey": "255211775190703847597530955573826158591",
                        "StartingHashKey": "170141183460469231731687303715884105728"
                      },
                      "SequenceNumberRange": {
                        "StartingSequenceNumber": "49680958192661857280944903118436607111709734406398672930"
                      },
                      "ShardId": "shardId-444455556666"
                    },
                    {
                      "HashKeyRange": {
                        "EndingHashKey": "340282366920938463463374607431768211455",
                        "StartingHashKey": "255211775190703847597530955573826158592"
                      },
                      "SequenceNumberRange": {
                        "StartingSequenceNumber": "49680958192684158026143433741578142829982382767904653362"
                      },
                      "ShardId": "shardId-777788889999"
                    }
                  ]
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
                "Content-Length": "624",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "NextToken": "AAAAAAAAAAEiV685u0fPp0KFeVl2tMyh+4/QpGNKmKPZdf8sFR0mlXlhEPXkeXv0ilHWI2FhUQlnw6rhSAOb5QFKKXxzNe484ig4hnQsQ8Zdf+BvlBjQYAMKg4TMa0JiTQYl5VE4D9+7RuCt66mbWb/NqBaR3d+3gV+my+8rZmsXVHYgmGdXT0XZ4ZFxKvzmHk7WCA0waxsFyXJ7ojUTNNp9aX5/4dlVgPPi7LeZFGQgUvz9c4JnRkGtqhOCikIDHQKaW9EJbXA=",
                  "Shards": [
                    {
                      "HashKeyRange": {
                        "EndingHashKey": "85070591730234615865843651857942052863",
                        "StartingHashKey": "0"
                      },
                      "SequenceNumberRange": {
                        "StartingSequenceNumber": "49680958192617255790547841872153535675164437683386712066"
                      },
                      "ShardId": "shardId-123456789012"
                    }
                  ]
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
                "Content-Length": "662",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "NextToken": "AAAAAAAAAAEcnCD0HGRVH8MpVtJ1kJA3WXk5ZHahhALkihafu3aFcWaX4iiC3jpzHbnpAGhZIkoa03diC7lWc46F1zc7eWa61aFyP6afrKdXIZ56Ewkz+CpYK0OVmB1E82OFrJq1vNBDoYgGnFriVOZ/BuoJXsReswc+AXcdatskUcE/ewNamyKiVOKebCfk6RUsXVHb/bGXZ9KVWQKPeN+4MQ9kbRqLJ7YgmHAI0jghhrWuv6wKyJZU91SuRPPux4kibpn9124=",
                  "Shards": [
                    {
                      "HashKeyRange": {
                        "EndingHashKey": "170141183460469231731687303715884105727",
                        "StartingHashKey": "85070591730234615865843651857942052864"
                      },
                      "SequenceNumberRange": {
                        "StartingSequenceNumber": "49680958192639556535746372495295071393437086044892692498"
                      },
                      "ShardId": "shardId-111122223333"
                    }
                  ]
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
                "Content-Length": "663",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "NextToken": "AAAAAAAAAAHZESxQlsUmMefwIKUY+uALMHsPeZJO8UtmglNNy9I+c1NKPc30tXIBrfvBpnnffor0JBIuBbwPsgrOHoUf4oQHqWNdTn5U5P9KfeZWftJQHqFtqhT6zWm0FXZSnHw7i91ohVAbU/CbS55mMaXdbUIfhdTKgWVEts4U7/KJ9c24CzooFNLkJGeTbXSAWyvMdoshvCKT43Y5hebnPUhjk0CoW9QZp6klZm9OpAGIMik7qm2IFB6xoHomhSa0wHDcUvk=",
                  "Shards": [
                    {
                      "HashKeyRange": {
                        "EndingHashKey": "255211775190703847597530955573826158591",
                        "StartingHashKey": "170141183460469231731687303715884105728"
                      },
                      "SequenceNumberRange": {
                        "StartingSequenceNumber": "49680958192661857280944903118436607111709734406398672930"
                      },
                      "ShardId": "shardId-444455556666"
                    }
                  ]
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
                "Content-Length": "376",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "Shards": [
                    {
                      "HashKeyRange": {
                        "EndingHashKey": "340282366920938463463374607431768211455",
                        "StartingHashKey": "255211775190703847597530955573826158592"
                      },
                      "SequenceNumberRange": {
                        "StartingSequenceNumber": "49680958192684158026143433741578142829982382767904653362"
                      },
                      "ShardId": "shardId-777788889999"
                    }
                  ]
                }
                """
            ),
        )
    )
