# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("ListDomains")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Access-Control-Allow-Origin": "*",
                "x-amz-apigw-id": "IFV_-GH1IAMERDw=",
                "Cache-Control": "no-store, no-cache",
                "Access-Control-Expose-Headers": "Access-Control-Allow-Origin,x-amzn-errortype,x-amzn-requestid,x-amzn-trace-id",
                "Content-Type": "application/json",
                "Content-Length": "300",
                "Connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "domains": [
                    {
                      "arn": "arn:aws:health-agent:us-east-1:123456789012:domain/dom-uiqls66enux2xdjnh94dt",
                      "createdAt": 1796762101.191,
                      "domainId": "dom-uiqls66enux2xdjnh94dt",
                      "name": "integ-test-connecthealth-domain-3d3b5831985c04b7",
                      "status": "ACTIVE"
                    }
                  ]
                }
                """
            ),
        )
    )
