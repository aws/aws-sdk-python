# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("SendMessageBatch")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "330",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "Successful": [
                    {
                      "Id": "keep",
                      "MD5OfMessageBody": "18ccf61d533b600bbf5a963359223fe4",
                      "MessageId": "00000000-0000-4000-8000-000000000001"
                    },
                    {
                      "Id": "drop",
                      "MD5OfMessageBody": "6e9d25362c485bc3c90c818dfac5dc49",
                      "MessageId": "00000000-0000-4000-8000-000000000002"
                    }
                  ]
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("ReceiveMessage")
        .times(2)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "1236",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "Messages": [
                    {
                      "Body": "keep",
                      "MD5OfBody": "18ccf61d533b600bbf5a963359223fe4",
                      "MessageId": "00000000-0000-4000-8000-000000000001",
                      "ReceiptHandle": "AQEBcTmiUNmZYPXVKzrnWYUgZ8ZMx2k4mYDEAcSjseHTZePyvrdMr7um1x/ekaQo0PL3hdJWrSzDYjyVWTRg4l05t3d9GMxJsAUaLB4Vk7M6UXVlRN8W92nC9rDP7X9A4ETUZXZzMKcOLP2hzGWY5LNpBOTpfkliyfwNSZfF68ojV/fLtlErzsZ17ymHcpe7hFzUsDPmVoFntIg5l1otNs5njhFVbEc6botNZpV69ea+w6IQh2pLdeCB66ejBVlDJfo5c7U/tqcgssrbkgafVOUQpwQdu+tIEuPNzby5C7F+Thw0Yt7FkDUXs9KAxicUcpfMPr3V3ROATrOJgisWBIdanwdc/RxGU8tzwIR3FQI1mI2TeL34hEi92UotenN5YFGyzVqAohBS1s8lfGnko++o2UUrgUhJ+p+mLncaQ7jXr1k="
                    },
                    {
                      "Body": "drop",
                      "MD5OfBody": "6e9d25362c485bc3c90c818dfac5dc49",
                      "MessageId": "00000000-0000-4000-8000-000000000002",
                      "ReceiptHandle": "AQEB/1/pZNZe1fEEfdOFZ7JKo/X498ZYo/Eryz+K8QLl8bWRCULAayHPEOfSKNFUpW2FEx7YUV2SLEgG1IblUqQGINRk0smpY8x3TcMQZ8iNHHyKSUeL/TSZRJNwGV5Ec8ZLAhlrUYXQEXrGzSiGqSZ9GQ1kJsJEez0ayWWMGaj5HAnkFD2hhJwvS9dTaLN0Nw79ga7cdYK8o9HFAUOygaSAAOv/QrX6je0YHS/pqy2DSaejnBbIJJPRPaXHA/EQ5VGQiyz8LBqRK3ypOoccETvL8a6WzNR7mXfIlUlHVQI3CmK7twsauXtspnRACGEr33j6XMDImG4r87alQTNYbmg7SAZP51JUqdj1KhH+XOH7Bs0XeN4zGcoTMRn294A5qcdyNWlKC5IVPoTl0rldTfvpTxzryOzrjdPOd8A+GfyojPU="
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
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "629",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "Messages": [
                    {
                      "Body": "keep",
                      "MD5OfBody": "18ccf61d533b600bbf5a963359223fe4",
                      "MessageId": "00000000-0000-4000-8000-000000000001",
                      "ReceiptHandle": "AQEBF9dEc3jkVKYtQSK0odHKjKItsUYG68FZxg3bkpc1MMMYeMyifEyDwVIqwE8EMXjwr76oXVXolQDjPQ37RscXPaoS7nNy9HAjcFve6dOirDVygW5SsoORbTRccvHVSPVvbDWD6wQaNRcWKlHAoNrUW6SpH3UXB/t0KVuk+ZRhNZO0+z3IpL2dLln2Y9WJH9/9NSLhh3Ya8kzQe+aey0lu0np00P6UNW1i+tqXcKVpNMY+BapiP07RkMWTg8dSN+TGhX77zUUOUSRYsvHMCF2YN3DJdWtBn3DZJkBBjLxBC7ZNuTtxxlD41/xVTrwoHZnJXH304wixIs0yKVix/jwVtG/isEp6WVc0w3ZN1t6uc6lHhUufDvaziHuJIKxE/rE9kijaH3YDbrvARkQndGIjr1BhMD5tV6eeGjBlrhLrm8U="
                    }
                  ]
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("DeleteMessage")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "0",
                "connection": "keep-alive",
            },
            body=b"",
        )
    )
