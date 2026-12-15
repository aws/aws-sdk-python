# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("ListSubscriptions")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Access-Control-Allow-Origin": "*",
                "x-amz-apigw-id": "IFWABEKuIAMEZZQ=",
                "Cache-Control": "no-store, no-cache",
                "Access-Control-Expose-Headers": "Access-Control-Allow-Origin,x-amzn-errortype,x-amzn-requestid,x-amzn-trace-id",
                "Content-Type": "application/json",
                "Content-Length": "577",
                "Connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "nextToken": null,
                  "subscriptions": [
                    {
                      "activatedAt": null,
                      "arn": "arn:aws:health-agent:us-east-1:123456789012:domain/dom-uiqls66enux2xdjnh94dt/subscription/sub-nV85XTDWNWv8kmqiKJVTs",
                      "createdAt": 1796762101.305,
                      "deactivatedAt": null,
                      "domainId": "dom-uiqls66enux2xdjnh94dt",
                      "externalId": null,
                      "lastUpdatedAt": 1796762101.305,
                      "sourceSystemId": null,
                      "status": "ACTIVE",
                      "subscriptionId": "sub-nV85XTDWNWv8kmqiKJVTs",
                      "subscriptionPlan": null,
                      "subscriptionPlanUpdatedAt": null
                    }
                  ]
                }
                """
            ),
        )
    )
