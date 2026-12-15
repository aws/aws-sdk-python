# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("ListRolePolicies")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "322",
            },
            body=cleandoc(
                r"""
                <ListRolePoliciesResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">
                  <ListRolePoliciesResult>
                    <IsTruncated>false</IsTruncated>
                    <PolicyNames/>
                  </ListRolePoliciesResult>
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000001</RequestId>
                  </ResponseMetadata>
                </ListRolePoliciesResponse>
                """
            ),
        )
    )
    (
        controller.expect_operation("DeleteRole")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "199",
            },
            body=cleandoc(
                r"""
                <DeleteRoleResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000002</RequestId>
                  </ResponseMetadata>
                </DeleteRoleResponse>
                """
            ),
        )
    )
