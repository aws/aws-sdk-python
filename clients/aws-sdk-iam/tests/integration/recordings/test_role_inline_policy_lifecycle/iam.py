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
                "Content-Length": "960",
            },
            body=cleandoc(
                r"""
                <CreateRoleResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">
                  <CreateRoleResult>
                    <Role>
                      <AssumeRolePolicyDocument>%7B%22Version%22%3A%20%222012-10-17%22%2C%20%22Statement%22%3A%20%5B%7B%22Effect%22%3A%20%22Allow%22%2C%20%22Principal%22%3A%20%7B%22Service%22%3A%20%22ec2.amazonaws.com%22%7D%2C%20%22Action%22%3A%20%22sts%3AAssumeRole%22%7D%5D%7D</AssumeRolePolicyDocument>
                      <RoleId>AROARECORDED000000001</RoleId>
                      <Tags>
                        <member>
                          <Value>IntegTest</Value>
                          <Key>Purpose</Key>
                        </member>
                      </Tags>
                      <Path>/</Path>
                      <RoleName>aws-sdk-python-integ-role-ab9bb44c8a655f6e</RoleName>
                      <Arn>arn:aws:iam::123456789012:role/aws-sdk-python-integ-role-ab9bb44c8a655f6e</Arn>
                      <CreateDate>2026-12-08T16:28:46Z</CreateDate>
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
        controller.expect_operation("ListRoleTags")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "401",
            },
            body=cleandoc(
                r"""
                <ListRoleTagsResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">
                  <ListRoleTagsResult>
                    <IsTruncated>false</IsTruncated>
                    <Tags>
                      <member>
                        <Value>IntegTest</Value>
                        <Key>Purpose</Key>
                      </member>
                    </Tags>
                  </ListRoleTagsResult>
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000002</RequestId>
                  </ResponseMetadata>
                </ListRoleTagsResponse>
                """
            ),
        )
    )
    (
        controller.expect_operation("GetRole")
        .times(2)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "1059",
            },
            body=cleandoc(
                r"""
                <GetRoleResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">
                  <GetRoleResult>
                    <Role>
                      <AssumeRolePolicyDocument>%7B%22Version%22%3A%222012-10-17%22%2C%22Statement%22%3A%5B%7B%22Effect%22%3A%22Allow%22%2C%22Principal%22%3A%7B%22Service%22%3A%22ec2.amazonaws.com%22%7D%2C%22Action%22%3A%22sts%3AAssumeRole%22%7D%5D%7D</AssumeRolePolicyDocument>
                      <RoleId>AROARECORDED000000001</RoleId>
                      <Tags>
                        <member>
                          <Value>IntegTest</Value>
                          <Key>Purpose</Key>
                        </member>
                      </Tags>
                      <MaxSigninSessionDuration>3600</MaxSigninSessionDuration>
                      <Path>/</Path>
                      <MaxSessionDuration>3600</MaxSessionDuration>
                      <RoleLastUsed/>
                      <RoleName>aws-sdk-python-integ-role-ab9bb44c8a655f6e</RoleName>
                      <Arn>arn:aws:iam::123456789012:role/aws-sdk-python-integ-role-ab9bb44c8a655f6e</Arn>
                      <CreateDate>2026-12-08T16:28:46Z</CreateDate>
                    </Role>
                  </GetRoleResult>
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000003</RequestId>
                  </ResponseMetadata>
                </GetRoleResponse>
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "1059",
            },
            body=cleandoc(
                r"""
                <GetRoleResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">
                  <GetRoleResult>
                    <Role>
                      <AssumeRolePolicyDocument>%7B%22Version%22%3A%222012-10-17%22%2C%22Statement%22%3A%5B%7B%22Effect%22%3A%22Allow%22%2C%22Principal%22%3A%7B%22Service%22%3A%22ec2.amazonaws.com%22%7D%2C%22Action%22%3A%22sts%3AAssumeRole%22%7D%5D%7D</AssumeRolePolicyDocument>
                      <RoleId>AROARECORDED000000001</RoleId>
                      <Tags>
                        <member>
                          <Value>IntegTest</Value>
                          <Key>Purpose</Key>
                        </member>
                      </Tags>
                      <MaxSigninSessionDuration>3600</MaxSigninSessionDuration>
                      <Path>/</Path>
                      <MaxSessionDuration>3600</MaxSessionDuration>
                      <RoleLastUsed/>
                      <RoleName>aws-sdk-python-integ-role-ab9bb44c8a655f6e</RoleName>
                      <Arn>arn:aws:iam::123456789012:role/aws-sdk-python-integ-role-ab9bb44c8a655f6e</Arn>
                      <CreateDate>2026-12-08T16:28:46Z</CreateDate>
                    </Role>
                  </GetRoleResult>
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000009</RequestId>
                  </ResponseMetadata>
                </GetRoleResponse>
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
                    <RequestId>00000000-0000-4000-8000-000000000004</RequestId>
                  </ResponseMetadata>
                </PutRolePolicyResponse>
                """
            ),
        )
    )
    (
        controller.expect_operation("ListRolePolicies")
        .times(2)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "370",
            },
            body=cleandoc(
                r"""
                <ListRolePoliciesResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">
                  <ListRolePoliciesResult>
                    <IsTruncated>false</IsTruncated>
                    <PolicyNames>
                      <member>inline</member>
                    </PolicyNames>
                  </ListRolePoliciesResult>
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000005</RequestId>
                  </ResponseMetadata>
                </ListRolePoliciesResponse>
                """
            ),
        )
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
                    <RequestId>00000000-0000-4000-8000-000000000008</RequestId>
                  </ResponseMetadata>
                </ListRolePoliciesResponse>
                """
            ),
        )
    )
    (
        controller.expect_operation("GetRolePolicy")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "591",
            },
            body=cleandoc(
                r"""
                <GetRolePolicyResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">
                  <GetRolePolicyResult>
                    <PolicyDocument>%7B%22Version%22%3A%20%222012-10-17%22%2C%20%22Statement%22%3A%20%5B%7B%22Effect%22%3A%20%22Allow%22%2C%20%22Action%22%3A%20%22s3%3AListAllMyBuckets%22%2C%20%22Resource%22%3A%20%22%2A%22%7D%5D%7D</PolicyDocument>
                    <PolicyName>inline</PolicyName>
                    <RoleName>aws-sdk-python-integ-role-ab9bb44c8a655f6e</RoleName>
                  </GetRolePolicyResult>
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000006</RequestId>
                  </ResponseMetadata>
                </GetRolePolicyResponse>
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
                    <RequestId>00000000-0000-4000-8000-000000000007</RequestId>
                  </ResponseMetadata>
                </DeleteRolePolicyResponse>
                """
            ),
        )
    )
