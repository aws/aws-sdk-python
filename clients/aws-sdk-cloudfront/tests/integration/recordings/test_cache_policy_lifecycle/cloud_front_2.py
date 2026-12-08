# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("GetCachePolicy")
        .times(1)
        .respond_with(
            status_code=404,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "318",
            },
            body=cleandoc(
                r"""
                <?xml version="1.0"?>
                <ErrorResponse xmlns="http://cloudfront.amazonaws.com/doc/2020-05-31/">
                  <Error>
                    <Type>Sender</Type>
                    <Code>NoSuchCachePolicy</Code>
                    <Message>The specified cache policy does not exist.</Message>
                  </Error>
                  <RequestId>00000000-0000-4000-8000-000000000001</RequestId>
                </ErrorResponse>
                """
            ),
        )
    )
