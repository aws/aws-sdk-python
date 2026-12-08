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
                  <LastModifiedTime>2026-12-08T18:31:58.444Z</LastModifiedTime>
                  <CachePolicyConfig>
                    <Comment>aws-sdk-python integration test</Comment>
                    <Name>aws-sdk-python-integ-8d5eb12ec8f5896f</Name>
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
        .times(5)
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
                  <LastModifiedTime>2026-12-08T18:31:58.444Z</LastModifiedTime>
                  <CachePolicyConfig>
                    <Comment>aws-sdk-python integration test</Comment>
                    <Name>aws-sdk-python-integ-8d5eb12ec8f5896f</Name>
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
                "ETag": "E23ZP02F085DFQ",
                "Content-Type": "text/xml",
                "Content-Length": "976",
            },
            body=cleandoc(
                r"""
                <?xml version="1.0"?>
                <CachePolicy xmlns="http://cloudfront.amazonaws.com/doc/2020-05-31/">
                  <Id>00000000-0000-4000-8000-000000000001</Id>
                  <LastModifiedTime>2026-12-08T18:31:58.444Z</LastModifiedTime>
                  <CachePolicyConfig>
                    <Comment>aws-sdk-python integration test</Comment>
                    <Name>aws-sdk-python-integ-8d5eb12ec8f5896f</Name>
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
                  <LastModifiedTime>2026-12-08T18:31:58.512Z</LastModifiedTime>
                  <CachePolicyConfig>
                    <Comment>aws-sdk-python integration test</Comment>
                    <Name>aws-sdk-python-integ-8d5eb12ec8f5896f</Name>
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
                  <RequestId>00000000-0000-4000-8000-000000000002</RequestId>
                </ErrorResponse>
                """
            ),
        )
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
                  <RequestId>00000000-0000-4000-8000-000000000003</RequestId>
                </ErrorResponse>
                """
            ),
        )
    )
    (
        controller.expect_operation("UpdateCachePolicy")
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
                  <LastModifiedTime>2026-12-08T18:31:58.512Z</LastModifiedTime>
                  <CachePolicyConfig>
                    <Comment>aws-sdk-python integration test</Comment>
                    <Name>aws-sdk-python-integ-8d5eb12ec8f5896f</Name>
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
