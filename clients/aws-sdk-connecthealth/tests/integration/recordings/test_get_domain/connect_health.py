# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("GetDomain")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Access-Control-Allow-Origin": "*",
                "x-amz-apigw-id": "IFV__GtioAMEXEQ=",
                "Cache-Control": "no-store, no-cache",
                "Access-Control-Expose-Headers": "Access-Control-Allow-Origin,x-amzn-errortype,x-amzn-requestid,x-amzn-trace-id",
                "Content-Type": "application/json",
                "Content-Length": "435",
                "Connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "accountId": "123456789012",
                  "arn": "arn:aws:health-agent:us-east-1:123456789012:domain/dom-uiqls66enux2xdjnh94dt",
                  "createdAt": 1796762101.191,
                  "domainId": "dom-uiqls66enux2xdjnh94dt",
                  "encryptionContext": {
                    "encryptionType": "AWS_OWNED_KEY"
                  },
                  "name": "integ-test-connecthealth-domain-3d3b5831985c04b7",
                  "onboardingGeneration": "A2A_STREAMING",
                  "status": "ACTIVE",
                  "tags": {
                    "Purpose": "IntegTest"
                  }
                }
                """
            ),
        )
    )
