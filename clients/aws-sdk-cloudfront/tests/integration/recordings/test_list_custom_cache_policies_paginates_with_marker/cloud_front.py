# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("CreateCachePolicy")
        .times(2)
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
                  <LastModifiedTime>2026-12-08T18:32:00.270Z</LastModifiedTime>
                  <CachePolicyConfig>
                    <Comment>aws-sdk-python integration test</Comment>
                    <Name>aws-sdk-python-integ-fbe97df3344e422d</Name>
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
            status_code=201,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "ETag": "E23ZP02F085DFQ",
                "Location": "https://cloudfront.amazonaws.com/2020-05-31/cache-policy/00000000-0000-4000-8000-000000000002",
                "Content-Type": "text/xml",
                "Content-Length": "976",
            },
            body=cleandoc(
                r"""
                <?xml version="1.0"?>
                <CachePolicy xmlns="http://cloudfront.amazonaws.com/doc/2020-05-31/">
                  <Id>00000000-0000-4000-8000-000000000002</Id>
                  <LastModifiedTime>2026-12-08T18:32:00.317Z</LastModifiedTime>
                  <CachePolicyConfig>
                    <Comment>aws-sdk-python integration test</Comment>
                    <Name>aws-sdk-python-integ-4aeedcf5e092f8f3</Name>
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
        .times(2)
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
                  <LastModifiedTime>2026-12-08T18:32:00.270Z</LastModifiedTime>
                  <CachePolicyConfig>
                    <Comment>aws-sdk-python integration test</Comment>
                    <Name>aws-sdk-python-integ-fbe97df3344e422d</Name>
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
                  <Id>00000000-0000-4000-8000-000000000002</Id>
                  <LastModifiedTime>2026-12-08T18:32:00.317Z</LastModifiedTime>
                  <CachePolicyConfig>
                    <Comment>aws-sdk-python integration test</Comment>
                    <Name>aws-sdk-python-integ-4aeedcf5e092f8f3</Name>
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
        controller.expect_operation("ListCachePolicies")
        .times(2)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "1369",
            },
            body=cleandoc(
                r"""
                <?xml version="1.0"?>
                <CachePolicyList xmlns="http://cloudfront.amazonaws.com/doc/2020-05-31/">
                  <NextMarker>00000000-0000-4000-8000-000000000002</NextMarker>
                  <MaxItems>1</MaxItems>
                  <Quantity>1</Quantity>
                  <Items>
                    <CachePolicySummary>
                      <Type>custom</Type>
                      <CachePolicy>
                        <Id>00000000-0000-4000-8000-000000000002</Id>
                        <LastModifiedTime>2026-12-08T18:32:00.317Z</LastModifiedTime>
                        <CachePolicyConfig>
                          <Comment>aws-sdk-python integration test</Comment>
                          <Name>aws-sdk-python-integ-4aeedcf5e092f8f3</Name>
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
                    </CachePolicySummary>
                  </Items>
                </CachePolicyList>
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "1305",
            },
            body=cleandoc(
                r"""
                <?xml version="1.0"?>
                <CachePolicyList xmlns="http://cloudfront.amazonaws.com/doc/2020-05-31/">
                  <MaxItems>1</MaxItems>
                  <Quantity>1</Quantity>
                  <Items>
                    <CachePolicySummary>
                      <Type>custom</Type>
                      <CachePolicy>
                        <Id>00000000-0000-4000-8000-000000000001</Id>
                        <LastModifiedTime>2026-12-08T18:32:00.270Z</LastModifiedTime>
                        <CachePolicyConfig>
                          <Comment>aws-sdk-python integration test</Comment>
                          <Name>aws-sdk-python-integ-fbe97df3344e422d</Name>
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
                    </CachePolicySummary>
                  </Items>
                </CachePolicyList>
                """
            ),
        )
    )
