# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("ListQueues")
        .times(3)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "562",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "NextToken": "AAcAAgGAARQ-9nfP1rt-yNPiePSzxBMlAAAAAQAET2RpbgAVMgAAAIAAAAAMBq3CZZktVH0BMcApACAM5kNVDbFWnAdW7Pu-Y2CJuc4FH19DxpxQ2jdNkHQnKQIAAAAADAAAEAAAAAAAAAAAAAAAAADW7GouPPbAROLKLoUauQTB_____wAAAAEAAAAAAAAAAAAAAAEAAACR4dUkn5a2xyW2bjvDh9F2kCzmb5EaAk86G_IHo3g_YKGRQUKuiKGvgAw880kn_0IWEdQYNKDXo41s7pPnVj3iUk3VP4c5WQIzkhVQ28s7CXzayvBvlINc2OsJ9w0N21BQIWE1PgWc6ZzqGKkDJQT0wbjAHZ5uG2_Emwno7yKIfdj04s2Pj9UqOFJen9kNN7euBqUudOhsqW_X_pqZZ3Dld4o=",
                  "QueueUrls": [
                    "https://sqs.us-west-2.amazonaws.com/123456789012/aws-sdk-python-integ-list-e419b684237574ec0"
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
                "Content-Length": "562",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "NextToken": "AAcAAgGAARRraCXX3W2wHwO44_o-nLbQAAAAAQAET2RpbgAVMgAAAIAAAAAMQfU9dTa_X1kzY3saACDn6T3fdWCKN7A2UNglGu_H7ra3TeRNArp7gXWdRk6nHwIAAAAADAAAEAAAAAAAAAAAAAAAAADFpM1t7yrkclvQEyUd3LkY_____wAAAAEAAAAAAAAAAAAAAAEAAACRGZqC2xisxnLPrVk6BEhhx7fP2PWHqm3ZDu5gm0ei3o3GrV4QJarkZh3vCOXBkGRFRMXmpKtYwA0hnVsrjb-TzMD2_-PM3-O3ef-9rxbQNomgQcAdjSm9a7e27UIOVRjDWD2j5Om5eSq-vfeZxPy5bLOqNoxlGK9SkH3XCK6S_T8vypLpgNcaMD2jwBDQj7MQAsQofzYWOuBnHe5BzgzPmK4=",
                  "QueueUrls": [
                    "https://sqs.us-west-2.amazonaws.com/123456789012/aws-sdk-python-integ-list-e419b684237574ec1"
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
                "Content-Length": "123",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "QueueUrls": [
                    "https://sqs.us-west-2.amazonaws.com/123456789012/aws-sdk-python-integ-list-e419b684237574ec2"
                  ]
                }
                """
            ),
        )
    )
