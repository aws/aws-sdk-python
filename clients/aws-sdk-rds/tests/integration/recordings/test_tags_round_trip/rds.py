# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("CreateDBParameterGroup")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Strict-Transport-Security": "max-age=31536000",
                "Content-Type": "text/xml",
                "Content-Length": "685",
            },
            body=cleandoc(
                r"""
                <CreateDBParameterGroupResponse xmlns="http://rds.amazonaws.com/doc/2014-10-31/">
                  <CreateDBParameterGroupResult>
                    <DBParameterGroup>
                      <DBParameterGroupFamily>mysql8.0</DBParameterGroupFamily>
                      <DBParameterGroupName>aws-sdk-python-integ-pg-d1d405924f20117b</DBParameterGroupName>
                      <DBParameterGroupArn>arn:aws:rds:us-west-2:123456789012:pg:aws-sdk-python-integ-pg-d1d405924f20117b</DBParameterGroupArn>
                      <Description>aws-sdk-python integration test</Description>
                    </DBParameterGroup>
                  </CreateDBParameterGroupResult>
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000001</RequestId>
                  </ResponseMetadata>
                </CreateDBParameterGroupResponse>
                """
            ),
        )
    )
    (
        controller.expect_operation("DescribeDBParameterGroups")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Strict-Transport-Security": "max-age=31536000",
                "Content-Type": "text/xml",
                "Content-Length": "758",
            },
            body=cleandoc(
                r"""
                <DescribeDBParameterGroupsResponse xmlns="http://rds.amazonaws.com/doc/2014-10-31/">
                  <DescribeDBParameterGroupsResult>
                    <DBParameterGroups>
                      <DBParameterGroup>
                        <DBParameterGroupFamily>mysql8.0</DBParameterGroupFamily>
                        <DBParameterGroupName>aws-sdk-python-integ-pg-d1d405924f20117b</DBParameterGroupName>
                        <DBParameterGroupArn>arn:aws:rds:us-west-2:123456789012:pg:aws-sdk-python-integ-pg-d1d405924f20117b</DBParameterGroupArn>
                        <Description>aws-sdk-python integration test</Description>
                      </DBParameterGroup>
                    </DBParameterGroups>
                  </DescribeDBParameterGroupsResult>
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000002</RequestId>
                  </ResponseMetadata>
                </DescribeDBParameterGroupsResponse>
                """
            ),
        )
    )
    (
        controller.expect_operation("AddTagsToResource")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Strict-Transport-Security": "max-age=31536000",
                "Content-Type": "text/xml",
                "Content-Length": "212",
            },
            body=cleandoc(
                r"""
                <AddTagsToResourceResponse xmlns="http://rds.amazonaws.com/doc/2014-10-31/">
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000003</RequestId>
                  </ResponseMetadata>
                </AddTagsToResourceResponse>
                """
            ),
        )
    )
    (
        controller.expect_operation("ListTagsForResource")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Strict-Transport-Security": "max-age=31536000",
                "Content-Type": "text/xml",
                "Content-Length": "540",
            },
            body=cleandoc(
                r"""
                <ListTagsForResourceResponse xmlns="http://rds.amazonaws.com/doc/2014-10-31/">
                  <ListTagsForResourceResult>
                    <TagList>
                      <Tag>
                        <Value/>
                        <Key>Empty</Key>
                      </Tag>
                      <Tag>
                        <Value>sdk team</Value>
                        <Key>Owner</Key>
                      </Tag>
                      <Tag>
                        <Value>IntegTest</Value>
                        <Key>Purpose</Key>
                      </Tag>
                    </TagList>
                  </ListTagsForResourceResult>
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000004</RequestId>
                  </ResponseMetadata>
                </ListTagsForResourceResponse>
                """
            ),
        )
    )
    (
        controller.expect_operation("DeleteDBParameterGroup")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Strict-Transport-Security": "max-age=31536000",
                "Content-Type": "text/xml",
                "Content-Length": "222",
            },
            body=cleandoc(
                r"""
                <DeleteDBParameterGroupResponse xmlns="http://rds.amazonaws.com/doc/2014-10-31/">
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000005</RequestId>
                  </ResponseMetadata>
                </DeleteDBParameterGroupResponse>
                """
            ),
        )
    )
