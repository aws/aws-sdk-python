# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("CreateBucket")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amz-id-2": "RECORDED-HOST-ID",
                "x-amz-request-id": "RECORDED-REQUEST-ID",
                "Server": "AmazonS3",
                "Location": "/integ-test-connecthealth-bucket-4705b16215bd8919",
                "x-amz-bucket-arn": "arn:aws:s3:::integ-test-connecthealth-bucket-4705b16215bd8919",
                "Content-Length": "0",
            },
            body=b"",
        )
    )
    (
        controller.expect_operation("ListObjectsV2")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amz-id-2": "RECORDED-HOST-ID",
                "x-amz-request-id": "RECORDED-REQUEST-ID",
                "Server": "AmazonS3",
                "x-amz-bucket-region": "us-east-1",
                "Content-Type": "application/xml",
                "Transfer-Encoding": "chunked",
            },
            body=cleandoc(
                r"""
                <?xml version="1.0" encoding="UTF-8"?>
                <ListBucketResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/">
                  <Name>integ-test-connecthealth-bucket-4705b16215bd8919</Name>
                  <Prefix/>
                  <KeyCount>1</KeyCount>
                  <MaxKeys>1000</MaxKeys>
                  <IsTruncated>false</IsTruncated>
                  <Contents>
                    <Key>clinical-notes/.health_agent_streaming_s3_access_check</Key>
                    <LastModified>2026-12-08T20:35:02.000Z</LastModified>
                    <ETag>&quot;9c676f3b779c6ca903d29bba380a58b3&quot;</ETag>
                    <ChecksumAlgorithm>CRC32</ChecksumAlgorithm>
                    <ChecksumType>FULL_OBJECT</ChecksumType>
                    <Size>40</Size>
                    <StorageClass>STANDARD</StorageClass>
                  </Contents>
                </ListBucketResult>
                """
            ),
        )
    )
    (
        controller.expect_operation("DeleteObjects")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amz-id-2": "RECORDED-HOST-ID",
                "x-amz-request-id": "RECORDED-REQUEST-ID",
                "Server": "AmazonS3",
                "Connection": "close",
                "Content-Type": "application/xml",
                "Transfer-Encoding": "chunked",
            },
            body=cleandoc(
                r"""
                <?xml version="1.0" encoding="UTF-8"?>
                <DeleteResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/">
                  <Deleted>
                    <Key>clinical-notes/.health_agent_streaming_s3_access_check</Key>
                  </Deleted>
                </DeleteResult>
                """
            ),
        )
    )
    (
        controller.expect_operation("DeleteBucket")
        .times(1)
        .respond_with(
            status_code=204,
            headers={
                "x-amz-id-2": "RECORDED-HOST-ID",
                "x-amz-request-id": "RECORDED-REQUEST-ID",
                "Server": "AmazonS3",
            },
            body=b"",
        )
    )
