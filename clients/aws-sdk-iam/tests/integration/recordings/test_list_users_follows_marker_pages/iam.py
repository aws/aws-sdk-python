# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("CreateUser")
        .times(3)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "632",
            },
            body=cleandoc(
                r"""
                <CreateUserResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">
                  <CreateUserResult>
                    <User>
                      <Path>/aws-sdk-python-integ-path-e095d60b2fcb72e0/</Path>
                      <UserName>aws-sdk-python-integ-page2-0caec0a6e2e05704</UserName>
                      <Arn>arn:aws:iam::123456789012:user/recorded-userrecorded-userrecorded-userrecorded-userrecorded-userrecorded-userrecorded</Arn>
                      <UserId>AIDARECORDED000000001</UserId>
                      <CreateDate>2026-12-08T16:28:47Z</CreateDate>
                    </User>
                  </CreateUserResult>
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000001</RequestId>
                  </ResponseMetadata>
                </CreateUserResponse>
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "632",
            },
            body=cleandoc(
                r"""
                <CreateUserResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">
                  <CreateUserResult>
                    <User>
                      <Path>/aws-sdk-python-integ-path-e095d60b2fcb72e0/</Path>
                      <UserName>aws-sdk-python-integ-page1-9d8ffffb9a66dee3</UserName>
                      <Arn>arn:aws:iam::123456789012:user/recorded-userrecorded-userrecorded-userrecorded-userrecorded-userrecorded-userrecorded</Arn>
                      <UserId>AIDARECORDED000000003</UserId>
                      <CreateDate>2026-12-08T16:28:47Z</CreateDate>
                    </User>
                  </CreateUserResult>
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000002</RequestId>
                  </ResponseMetadata>
                </CreateUserResponse>
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "632",
            },
            body=cleandoc(
                r"""
                <CreateUserResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">
                  <CreateUserResult>
                    <User>
                      <Path>/aws-sdk-python-integ-path-e095d60b2fcb72e0/</Path>
                      <UserName>aws-sdk-python-integ-page0-211ad34027de39f3</UserName>
                      <Arn>arn:aws:iam::123456789012:user/recorded-userrecorded-userrecorded-userrecorded-userrecorded-userrecorded-userrecorded</Arn>
                      <UserId>AIDARECORDED000000004</UserId>
                      <CreateDate>2026-12-08T16:28:47Z</CreateDate>
                    </User>
                  </CreateUserResult>
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000003</RequestId>
                  </ResponseMetadata>
                </CreateUserResponse>
                """
            ),
        )
    )
    (
        controller.expect_operation("ListUsers")
        .times(3)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "897",
            },
            body=cleandoc(
                r"""
                <ListUsersResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">
                  <ListUsersResult>
                    <IsTruncated>true</IsTruncated>
                    <Marker>AFGeOTmWj42I8JxyC3QLirVT07B0ePyrprfdduiFSSVrFrXdGY9EdVIEgizbwpAYBQK5lw0eTm6q39Vc0/IXBoUDvPG3ZUna6/qkh4O2AjUsqQXSjcqgueqli2ez+Y8ipOY/m9S54aGiAXqgeX5XatPsBAOrEddwaF4/Bw==</Marker>
                    <Users>
                      <member>
                        <Path>/aws-sdk-python-integ-path-e095d60b2fcb72e0/</Path>
                        <UserName>aws-sdk-python-integ-page0-211ad34027de39f3</UserName>
                        <Arn>arn:aws:iam::123456789012:user/recorded-userrecorded-userrecorded-userrecorded-userrecorded-userrecorded-userrecorded</Arn>
                        <UserId>AIDARECORDED000000004</UserId>
                        <CreateDate>2026-12-08T16:28:47Z</CreateDate>
                      </member>
                    </Users>
                  </ListUsersResult>
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000004</RequestId>
                  </ResponseMetadata>
                </ListUsersResponse>
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "897",
            },
            body=cleandoc(
                r"""
                <ListUsersResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">
                  <ListUsersResult>
                    <IsTruncated>true</IsTruncated>
                    <Marker>AD+T5iWxLEP3i5BZUmN8cz5OflofG7foU9+fMBVyIB0war01OcSfh8O1BMPojNyWrg7r+0x6S8gAHAVfhr7QK+dIBSVULlstrjueYX1ia14R1uXtIJcwfy6eI0MIqMlMkSB31umaCz3f85X1IAqijO9dXuFyeNv7waY+kg==</Marker>
                    <Users>
                      <member>
                        <Path>/aws-sdk-python-integ-path-e095d60b2fcb72e0/</Path>
                        <UserName>aws-sdk-python-integ-page1-9d8ffffb9a66dee3</UserName>
                        <Arn>arn:aws:iam::123456789012:user/recorded-userrecorded-userrecorded-userrecorded-userrecorded-userrecorded-userrecorded</Arn>
                        <UserId>AIDARECORDED000000003</UserId>
                        <CreateDate>2026-12-08T16:28:47Z</CreateDate>
                      </member>
                    </Users>
                  </ListUsersResult>
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000005</RequestId>
                  </ResponseMetadata>
                </ListUsersResponse>
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "708",
            },
            body=cleandoc(
                r"""
                <ListUsersResponse xmlns="https://iam.amazonaws.com/doc/2010-05-08/">
                  <ListUsersResult>
                    <IsTruncated>false</IsTruncated>
                    <Users>
                      <member>
                        <Path>/aws-sdk-python-integ-path-e095d60b2fcb72e0/</Path>
                        <UserName>aws-sdk-python-integ-page2-0caec0a6e2e05704</UserName>
                        <Arn>arn:aws:iam::123456789012:user/recorded-userrecorded-userrecorded-userrecorded-userrecorded-userrecorded-userrecorded</Arn>
                        <UserId>AIDARECORDED000000001</UserId>
                        <CreateDate>2026-12-08T16:28:47Z</CreateDate>
                      </member>
                    </Users>
                  </ListUsersResult>
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000006</RequestId>
                  </ResponseMetadata>
                </ListUsersResponse>
                """
            ),
        )
    )
