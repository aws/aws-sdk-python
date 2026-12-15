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
                      <DBParameterGroupName>aws-sdk-python-integ-pg-2c8600d79c5a9995</DBParameterGroupName>
                      <DBParameterGroupArn>arn:aws:rds:us-west-2:123456789012:pg:aws-sdk-python-integ-pg-2c8600d79c5a9995</DBParameterGroupArn>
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
        .times(4)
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
                        <DBParameterGroupName>aws-sdk-python-integ-pg-2c8600d79c5a9995</DBParameterGroupName>
                        <DBParameterGroupArn>arn:aws:rds:us-west-2:123456789012:pg:aws-sdk-python-integ-pg-2c8600d79c5a9995</DBParameterGroupArn>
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
                        <DBParameterGroupName>aws-sdk-python-integ-pg-2c8600d79c5a9995</DBParameterGroupName>
                        <DBParameterGroupArn>arn:aws:rds:us-west-2:123456789012:pg:aws-sdk-python-integ-pg-2c8600d79c5a9995</DBParameterGroupArn>
                        <Description>aws-sdk-python integration test</Description>
                      </DBParameterGroup>
                    </DBParameterGroups>
                  </DescribeDBParameterGroupsResult>
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000003</RequestId>
                  </ResponseMetadata>
                </DescribeDBParameterGroupsResponse>
                """
            ),
        )
        .respond_with(
            status_code=404,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Strict-Transport-Security": "max-age=31536000",
                "Content-Type": "text/xml",
                "Content-Length": "322",
            },
            body=cleandoc(
                r"""
                <ErrorResponse xmlns="http://rds.amazonaws.com/doc/2014-10-31/">
                  <Error>
                    <Type>Sender</Type>
                    <Code>DBParameterGroupNotFound</Code>
                    <Message>DBParameterGroup not found: aws-sdk-python-integ-pg-2c8600d79c5a9995</Message>
                  </Error>
                  <RequestId>00000000-0000-4000-8000-000000000005</RequestId>
                </ErrorResponse>
                """
            ),
        )
        .respond_with(
            status_code=404,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Strict-Transport-Security": "max-age=31536000",
                "Content-Type": "text/xml",
                "Content-Length": "322",
            },
            body=cleandoc(
                r"""
                <ErrorResponse xmlns="http://rds.amazonaws.com/doc/2014-10-31/">
                  <Error>
                    <Type>Sender</Type>
                    <Code>DBParameterGroupNotFound</Code>
                    <Message>DBParameterGroup not found: aws-sdk-python-integ-pg-2c8600d79c5a9995</Message>
                  </Error>
                  <RequestId>00000000-0000-4000-8000-000000000006</RequestId>
                </ErrorResponse>
                """
            ),
        )
    )
    (
        controller.expect_operation("DeleteDBParameterGroup")
        .times(2)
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
                    <RequestId>00000000-0000-4000-8000-000000000004</RequestId>
                  </ResponseMetadata>
                </DeleteDBParameterGroupResponse>
                """
            ),
        )
        .respond_with(
            status_code=404,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Strict-Transport-Security": "max-age=31536000",
                "Content-Type": "text/xml",
                "Content-Length": "322",
            },
            body=cleandoc(
                r"""
                <ErrorResponse xmlns="http://rds.amazonaws.com/doc/2014-10-31/">
                  <Error>
                    <Type>Sender</Type>
                    <Code>DBParameterGroupNotFound</Code>
                    <Message>DBParameterGroup not found: aws-sdk-python-integ-pg-2c8600d79c5a9995</Message>
                  </Error>
                  <RequestId>00000000-0000-4000-8000-000000000007</RequestId>
                </ErrorResponse>
                """
            ),
        )
    )
