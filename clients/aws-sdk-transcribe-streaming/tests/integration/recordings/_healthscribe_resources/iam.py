# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("CreateRole")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "1005",
            },
            body=cleandoc(
                r"""
                <CreateRoleResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">
                  <CreateRoleResult>
                    <Role>
                      <AssumeRolePolicyDocument>%7B%22Version%22%3A%20%222012-10-17%22%2C%20%22Statement%22%3A%20%5B%7B%22Effect%22%3A%20%22Allow%22%2C%20%22Principal%22%3A%20%7B%22Service%22%3A%20%5B%22transcribe.streaming.amazonaws.com%22%5D%7D%2C%20%22Action%22%3A%20%22sts%3AAssumeRole%22%7D%5D%7D</AssumeRolePolicyDocument>
                      <RoleId>AROARECORDED000000001</RoleId>
                      <Tags>
                        <member>
                          <Value>IntegTest</Value>
                          <Key>Purpose</Key>
                        </member>
                      </Tags>
                      <Path>/</Path>
                      <RoleName>integ-test-transcribe-streaming-role-ed579a9036b3f7b7</RoleName>
                      <Arn>arn:aws:iam::123456789012:role/integ-test-transcribe-streaming-role-ed579a9036b3f7b7</Arn>
                      <CreateDate>2026-12-08T20:35:21Z</CreateDate>
                    </Role>
                  </CreateRoleResult>
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000001</RequestId>
                  </ResponseMetadata>
                </CreateRoleResponse>
                """
            ),
        )
    )
    (
        controller.expect_operation("PutRolePolicy")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "205",
            },
            body=cleandoc(
                r"""
                <PutRolePolicyResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000002</RequestId>
                  </ResponseMetadata>
                </PutRolePolicyResponse>
                """
            ),
        )
    )
    (
        controller.expect_operation("DeleteRolePolicy")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "211",
            },
            body=cleandoc(
                r"""
                <DeleteRolePolicyResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000003</RequestId>
                  </ResponseMetadata>
                </DeleteRolePolicyResponse>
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
                    <RequestId>00000000-0000-4000-8000-000000000004</RequestId>
                  </ResponseMetadata>
                </DeleteRoleResponse>
                """
            ),
        )
    )
