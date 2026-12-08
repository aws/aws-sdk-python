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
                      <DBParameterGroupName>aws-sdk-python-integ-pg-ff36691ad640aac3</DBParameterGroupName>
                      <DBParameterGroupArn>arn:aws:rds:us-west-2:123456789012:pg:aws-sdk-python-integ-pg-ff36691ad640aac3</DBParameterGroupArn>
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
                        <DBParameterGroupName>aws-sdk-python-integ-pg-ff36691ad640aac3</DBParameterGroupName>
                        <DBParameterGroupArn>arn:aws:rds:us-west-2:123456789012:pg:aws-sdk-python-integ-pg-ff36691ad640aac3</DBParameterGroupArn>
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
        controller.expect_operation("ModifyDBParameterGroup")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Strict-Transport-Security": "max-age=31536000",
                "Content-Type": "text/xml",
                "Content-Length": "379",
            },
            body=cleandoc(
                r"""
                <ModifyDBParameterGroupResponse xmlns="http://rds.amazonaws.com/doc/2014-10-31/">
                  <ModifyDBParameterGroupResult>
                    <DBParameterGroupName>aws-sdk-python-integ-pg-ff36691ad640aac3</DBParameterGroupName>
                  </ModifyDBParameterGroupResult>
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000003</RequestId>
                  </ResponseMetadata>
                </ModifyDBParameterGroupResponse>
                """
            ),
        )
    )
    (
        controller.expect_operation("DescribeDBParameters")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Strict-Transport-Security": "max-age=31536000",
                "Content-Type": "text/xml",
                "Content-Length": "1361",
            },
            body=cleandoc(
                r"""
                <DescribeDBParametersResponse xmlns="http://rds.amazonaws.com/doc/2014-10-31/">
                  <DescribeDBParametersResult>
                    <Parameters>
                      <Parameter>
                        <AllowedValues>1-31536000</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>integer</DataType>
                        <Description>The number of seconds to wait for more data from a TCP/IP connection before aborting the read.</Description>
                        <ApplyMethod>immediate</ApplyMethod>
                        <Source>user</Source>
                        <ParameterName>net_read_timeout</ParameterName>
                        <IsModifiable>true</IsModifiable>
                        <ParameterValue>45</ParameterValue>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>1-31536000</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>integer</DataType>
                        <Description>The number of seconds the server waits for activity on a non-interactive TCP/IP or UNIX File connection before closing it.</Description>
                        <ApplyMethod>immediate</ApplyMethod>
                        <Source>user</Source>
                        <ParameterName>wait_timeout</ParameterName>
                        <IsModifiable>true</IsModifiable>
                        <ParameterValue>600</ParameterValue>
                      </Parameter>
                    </Parameters>
                  </DescribeDBParametersResult>
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000004</RequestId>
                  </ResponseMetadata>
                </DescribeDBParametersResponse>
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
