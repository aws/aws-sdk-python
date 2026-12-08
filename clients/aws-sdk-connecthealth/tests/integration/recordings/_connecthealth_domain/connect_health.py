# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("CreateDomain")
        .times(1)
        .respond_with(
            status_code=201,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Access-Control-Allow-Origin": "*",
                "x-amz-apigw-id": "IFV-WFluIAMEbdg=",
                "Cache-Control": "no-store, no-cache",
                "Access-Control-Expose-Headers": "Access-Control-Allow-Origin,x-amzn-errortype,x-amzn-requestid,x-amzn-trace-id",
                "Content-Type": "application/json",
                "Content-Length": "391",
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
                  "status": "ACTIVE"
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("CreateSubscription")
        .times(1)
        .respond_with(
            status_code=201,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Access-Control-Allow-Origin": "*",
                "x-amz-apigw-id": "IFV-ZFn1oAMEbdg=",
                "Cache-Control": "no-store, no-cache",
                "Access-Control-Expose-Headers": "Access-Control-Allow-Origin,x-amzn-errortype,x-amzn-requestid,x-amzn-trace-id",
                "Content-Type": "application/json",
                "Content-Length": "445",
                "Connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "accountId": null,
                  "activatedAt": null,
                  "arn": "arn:aws:health-agent:us-east-1:123456789012:domain/dom-uiqls66enux2xdjnh94dt/subscription/sub-nV85XTDWNWv8kmqiKJVTs",
                  "createdAt": 1796762101.305,
                  "deactivatedAt": null,
                  "domainId": "dom-uiqls66enux2xdjnh94dt",
                  "externalId": null,
                  "lastUpdatedAt": null,
                  "sourceSystemId": null,
                  "status": "ACTIVE",
                  "subscriptionId": "sub-nV85XTDWNWv8kmqiKJVTs",
                  "subscriptionPlan": null
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("DeactivateSubscription")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Access-Control-Allow-Origin": "*",
                "x-amz-apigw-id": "IFWAGFXHoAMEU1g=",
                "Cache-Control": "no-store, no-cache",
                "Access-Control-Expose-Headers": "Access-Control-Allow-Origin,x-amzn-errortype,x-amzn-requestid,x-amzn-trace-id",
                "Content-Type": "application/json",
                "Content-Length": "527",
                "Connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "subscription": {
                    "activatedAt": null,
                    "arn": "arn:aws:health-agent:us-east-1:123456789012:domain/dom-uiqls66enux2xdjnh94dt/subscription/sub-nV85XTDWNWv8kmqiKJVTs",
                    "createdAt": 1796762101.305,
                    "deactivatedAt": 1796762112.2,
                    "domainId": "dom-uiqls66enux2xdjnh94dt",
                    "externalId": null,
                    "lastUpdatedAt": 1796762112.2,
                    "sourceSystemId": null,
                    "status": "INACTIVE",
                    "subscriptionId": "sub-nV85XTDWNWv8kmqiKJVTs",
                    "subscriptionPlan": null,
                    "subscriptionPlanUpdatedAt": null
                  }
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("GetSubscription")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Access-Control-Allow-Origin": "*",
                "x-amz-apigw-id": "IFWAHFL4IAMEayw=",
                "Cache-Control": "no-store, no-cache",
                "Access-Control-Expose-Headers": "Access-Control-Allow-Origin,x-amzn-errortype,x-amzn-requestid,x-amzn-trace-id",
                "Content-Type": "application/json",
                "Content-Length": "527",
                "Connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "subscription": {
                    "activatedAt": null,
                    "arn": "arn:aws:health-agent:us-east-1:123456789012:domain/dom-uiqls66enux2xdjnh94dt/subscription/sub-nV85XTDWNWv8kmqiKJVTs",
                    "createdAt": 1796762101.305,
                    "deactivatedAt": 1796762112.2,
                    "domainId": "dom-uiqls66enux2xdjnh94dt",
                    "externalId": null,
                    "lastUpdatedAt": 1796762112.2,
                    "sourceSystemId": null,
                    "status": "INACTIVE",
                    "subscriptionId": "sub-nV85XTDWNWv8kmqiKJVTs",
                    "subscriptionPlan": null,
                    "subscriptionPlanUpdatedAt": null
                  }
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("DeleteDomain")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Access-Control-Allow-Origin": "*",
                "x-amz-apigw-id": "IFWAIG3-IAMEV0A=",
                "Cache-Control": "no-store, no-cache",
                "Access-Control-Expose-Headers": "Access-Control-Allow-Origin,x-amzn-errortype,x-amzn-requestid,x-amzn-trace-id",
                "Content-Type": "application/json",
                "Content-Length": "188",
                "Connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "arn": "arn:aws:health-agent:us-east-1:123456789012:domain/dom-uiqls66enux2xdjnh94dt",
                  "deletedAt": 1796762112.927,
                  "domainId": "dom-uiqls66enux2xdjnh94dt",
                  "status": "DELETED"
                }
                """
            ),
        )
    )
