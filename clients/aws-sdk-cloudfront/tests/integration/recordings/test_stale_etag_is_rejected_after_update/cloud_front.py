# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("CreateCachePolicy")
        .times(1)
        .respond_with(
            status_code=201,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "ETag": "E23ZP02F085DFQ",
                "Location": "https://cloudfront.amazonaws.com/2020-05-31/cache-policy/00000000-0000-4000-8000-000000000001",
                "Content-Type": "text/xml",
                "Content-Length": "976",
            },
            body=cleandoc(
                r"""
                <?xml version="1.0"?>
                <CachePolicy xmlns="http://cloudfront.amazonaws.com/doc/2020-05-31/">
                  <Id>00000000-0000-4000-8000-000000000001</Id>
                  <LastModifiedTime>2026-12-08T18:31:59.266Z</LastModifiedTime>
                  <CachePolicyConfig>
                    <Comment>aws-sdk-python integration test</Comment>
                    <Name>aws-sdk-python-integ-13a96ea6ddf935a0</Name>
                    <DefaultTTL>60</DefaultTTL>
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
        controller.expect_operation("GetCachePolicy")
        .times(3)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "ETag": "E23ZP02F085DFQ",
                "Content-Type": "text/xml",
                "Content-Length": "976",
            },
            body=cleandoc(
                r"""
                <?xml version="1.0"?>
                <CachePolicy xmlns="http://cloudfront.amazonaws.com/doc/2020-05-31/">
                  <Id>00000000-0000-4000-8000-000000000001</Id>
                  <LastModifiedTime>2026-12-08T18:31:59.266Z</LastModifiedTime>
                  <CachePolicyConfig>
                    <Comment>aws-sdk-python integration test</Comment>
                    <Name>aws-sdk-python-integ-13a96ea6ddf935a0</Name>
                    <DefaultTTL>60</DefaultTTL>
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
        controller.expect_operation("UpdateCachePolicy")
        .times(2)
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
        .respond_with(
            status_code=412,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "356",
            },
            body=cleandoc(
                r"""
                <?xml version="1.0"?>
                <ErrorResponse xmlns="http://cloudfront.amazonaws.com/doc/2020-05-31/">
                  <Error>
                    <Type>Sender</Type>
                    <Code>PreconditionFailed</Code>
                    <Message>The request failed because it didn't meet the preconditions for this operation.</Message>
                  </Error>
                  <RequestId>00000000-0000-4000-8000-000000000002</RequestId>
                </ErrorResponse>
                """
            ),
        )
    )
