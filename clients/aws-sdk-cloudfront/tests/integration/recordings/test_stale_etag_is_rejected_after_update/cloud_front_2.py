# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("GetCachePolicy")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "ETag": "ETVPDKIKX0DER",
                "Content-Type": "text/xml",
                "Content-Length": "977",
            },
            body=cleandoc(
                r"""
                <?xml version="1.0"?>
                <CachePolicy xmlns="http://cloudfront.amazonaws.com/doc/2020-05-31/">
                  <Id>00000000-0000-4000-8000-000000000001</Id>
                  <LastModifiedTime>2026-12-08T18:31:59.314Z</LastModifiedTime>
                  <CachePolicyConfig>
                    <Comment>aws-sdk-python integration test</Comment>
                    <Name>aws-sdk-python-integ-13a96ea6ddf935a0</Name>
                    <DefaultTTL>120</DefaultTTL>
                    <MaxTTL>3600</MaxTTL>
                    <MinTTL>0</MinTTL>
                    <ParametersInCacheKeyAndForwardedToOrigin>
                      <EnableAcceptEncodingGzip>false</EnableAcceptEncodingGzip>
                      <EnableAcceptEncodingBrotli>false</EnableAcceptEncodingBrotli>
                      <HeadersConfig>
                        <HeaderBehavior>none</HeaderBehavior>
                      </HeadersConfig>
                      <CookiesConfig>
                        <CookieBehavior>none</CookieBehavior>
                      </CookiesConfig>
                      <QueryStringsConfig>
                        <QueryStringBehavior>none</QueryStringBehavior>
                      </QueryStringsConfig>
                    </ParametersInCacheKeyAndForwardedToOrigin>
                  </CachePolicyConfig>
                </CachePolicy>
                """
            ),
        )
    )
    (
        controller.expect_operation("DeleteCachePolicy")
        .times(1)
        .respond_with(
            status_code=204,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
            },
            body=b"",
        )
    )
