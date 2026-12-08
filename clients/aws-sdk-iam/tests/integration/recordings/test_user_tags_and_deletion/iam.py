# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("CreateUser")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "670",
            },
            body=cleandoc(
                r"""
                <CreateUserResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">
                  <CreateUserResult>
                    <User>
                      <Path>/</Path>
                      <UserName>aws-sdk-python-integ-user-15a1e622c801fa3a</UserName>
                      <Arn>arn:aws:iam::123456789012:user/recorded-userrecorded-userrecorded-userrec</Arn>
                      <UserId>AIDARECORDED000000001</UserId>
                      <Tags>
                        <member>
                          <Value>IntegTest</Value>
                          <Key>Purpose</Key>
                        </member>
                      </Tags>
                      <CreateDate>2026-12-08T16:28:45Z</CreateDate>
                    </User>
                  </CreateUserResult>
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000001</RequestId>
                  </ResponseMetadata>
                </CreateUserResponse>
                """
            ),
        )
    )
    (
        controller.expect_operation("GetUser")
        .times(3)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "658",
            },
            body=cleandoc(
                r"""
                <GetUserResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">
                  <GetUserResult>
                    <User>
                      <Path>/</Path>
                      <UserName>aws-sdk-python-integ-user-15a1e622c801fa3a</UserName>
                      <Arn>arn:aws:iam::123456789012:user/recorded-userrecorded-userrecorded-userrec</Arn>
                      <UserId>AIDARECORDED000000001</UserId>
                      <Tags>
                        <member>
                          <Value>IntegTest</Value>
                          <Key>Purpose</Key>
                        </member>
                      </Tags>
                      <CreateDate>2026-12-08T16:28:45Z</CreateDate>
                    </User>
                  </GetUserResult>
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000002</RequestId>
                  </ResponseMetadata>
                </GetUserResponse>
                """
            ),
        )
        .respond_with(
            status_code=404,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "321",
            },
            body=cleandoc(
                r"""
                <ErrorResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">
                  <Error>
                    <Type>Sender</Type>
                    <Code>NoSuchEntity</Code>
                    <Message>The user with name aws-sdk-python-integ-user-15a1e622c801fa3a cannot be found.</Message>
                  </Error>
                  <RequestId>00000000-0000-4000-8000-000000000006</RequestId>
                </ErrorResponse>
                """
            ),
        )
        .respond_with(
            status_code=404,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "321",
            },
            body=cleandoc(
                r"""
                <ErrorResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">
                  <Error>
                    <Type>Sender</Type>
                    <Code>NoSuchEntity</Code>
                    <Message>The user with name aws-sdk-python-integ-user-15a1e622c801fa3a cannot be found.</Message>
                  </Error>
                  <RequestId>00000000-0000-4000-8000-000000000007</RequestId>
                </ErrorResponse>
                """
            ),
        )
    )
    (
        controller.expect_operation("TagUser")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "193",
            },
            body=cleandoc(
                r"""
                <TagUserResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000003</RequestId>
                  </ResponseMetadata>
                </TagUserResponse>
                """
            ),
        )
    )
    (
        controller.expect_operation("ListUserTags")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "484",
            },
            body=cleandoc(
                r"""
                <ListUserTagsResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">
                  <ListUserTagsResult>
                    <IsTruncated>false</IsTruncated>
                    <Tags>
                      <member>
                        <Value>two</Value>
                        <Key>Stage</Key>
                      </member>
                      <member>
                        <Value>IntegTest</Value>
                        <Key>Purpose</Key>
                      </member>
                    </Tags>
                  </ListUserTagsResult>
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000004</RequestId>
                  </ResponseMetadata>
                </ListUserTagsResponse>
                """
            ),
        )
    )
    (
        controller.expect_operation("DeleteUser")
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
                <DeleteUserResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000005</RequestId>
                  </ResponseMetadata>
                </DeleteUserResponse>
                """
            ),
        )
    )
