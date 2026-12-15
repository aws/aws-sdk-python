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
                "Location": "/integ-test-transcribe-streaming-bucket-ed579a9036b3f7b7",
                "x-amz-bucket-arn": "arn:aws:s3:::integ-test-transcribe-streaming-bucket-ed579a9036b3f7b7",
                "Content-Length": "0",
            },
            body=b"",
        )
    )
    (
        controller.expect_operation("PutBucketTagging")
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
                  <Name>integ-test-transcribe-streaming-bucket-ed579a9036b3f7b7</Name>
                  <Prefix/>
                  <KeyCount>3</KeyCount>
                  <MaxKeys>1000</MaxKeys>
                  <IsTruncated>false</IsTruncated>
                  <Contents>
                    <Key>.write_access_check_file.temp</Key>
                    <LastModified>2026-12-08T20:35:35.000Z</LastModified>
                    <ETag>&quot;d751713988987e9331980363e24189ce&quot;</ETag>
                    <ChecksumAlgorithm>CRC64NVME</ChecksumAlgorithm>
                    <ChecksumType>FULL_OBJECT</ChecksumType>
                    <Size>2</Size>
                    <StorageClass>STANDARD</StorageClass>
                  </Contents>
                  <Contents>
                    <Key>healthscribe-streaming/b973685f-d36d-8e41-fc39-66d4244708be/post-stream-analytics/clinical-notes/clinicalDoc.json</Key>
                    <LastModified>2026-12-08T20:35:45.000Z</LastModified>
                    <ETag>&quot;72c42df70b6c9d76a17014c246821b12&quot;</ETag>
                    <ChecksumAlgorithm>CRC32</ChecksumAlgorithm>
                    <ChecksumType>FULL_OBJECT</ChecksumType>
                    <Size>958</Size>
                    <StorageClass>STANDARD</StorageClass>
                  </Contents>
                  <Contents>
                    <Key>healthscribe-streaming/b973685f-d36d-8e41-fc39-66d4244708be/post-stream-analytics/clinical-notes/transcript.json</Key>
                    <LastModified>2026-12-08T20:35:45.000Z</LastModified>
                    <ETag>&quot;f917957667a500a47c8856667ae0b72b&quot;</ETag>
                    <ChecksumAlgorithm>CRC32</ChecksumAlgorithm>
                    <ChecksumType>FULL_OBJECT</ChecksumType>
                    <Size>3106</Size>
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
                    <Key>healthscribe-streaming/b973685f-d36d-8e41-fc39-66d4244708be/post-stream-analytics/clinical-notes/clinicalDoc.json</Key>
                  </Deleted>
                  <Deleted>
                    <Key>healthscribe-streaming/b973685f-d36d-8e41-fc39-66d4244708be/post-stream-analytics/clinical-notes/transcript.json</Key>
                  </Deleted>
                  <Deleted>
                    <Key>.write_access_check_file.temp</Key>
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
