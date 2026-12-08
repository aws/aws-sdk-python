# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("SendMessage")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "115",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "MD5OfMessageBody": "eb61eead90e3b899c6bcbe27ac581660",
                  "MessageId": "00000000-0000-4000-8000-000000000001"
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("ReceiveMessage")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "630",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "Messages": [
                    {
                      "Body": "HELLO",
                      "MD5OfBody": "eb61eead90e3b899c6bcbe27ac581660",
                      "MessageId": "00000000-0000-4000-8000-000000000001",
                      "ReceiptHandle": "AQEBaSdGJmoLsTicA50svi8kehIlQ0L7FI/2hMrrKZyOdhDDvyzKUrgcdvyojRBlEoObgvEWhZ6bflXVN1uW3beI1z9K1TsVCX/apeq1D5arLKpjG719w4763+vFrtrDPLOiIyyWy/leDO/vV1tyhY6j1fRzMB5Hp+aPGpQjrtJA0HLLNJnT+ixUgWJZRqrnWIv9SpxFfi5LVOtj8j29tL7XB5tEkG6PihsHCahR4ijj0/xCaDcVkhzUJfYr4OuujsJ15gEpRGiCSxlhdt7LZedeWxU7j9VXGNRNAiWuL1kZSsroC6ahZCtoQJJlyjC/2RO+OET8Ic35neg34euLeWPYzw3FHH8VJQ3I1pPRmrMMSajrUwdqEEWidBrHAZvVa3Tsnh99b4V8Vjl5X4nOFWeVB+AM4klUJoWo1vLMlqgcWS8="
                    }
                  ]
                }
                """
            ),
        )
    )
