# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("SendMessage")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "179",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "MD5OfMessageAttributes": "0555d45dd028162bfa421759d09fcc5c",
                  "MD5OfMessageBody": "eb61eead90e3b899c6bcbe27ac581660",
                  "MessageId": "00000000-0000-4000-8000-000000000001"
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("ReceiveMessage")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "1021",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "Messages": [
                    {
                      "Body": "HELLO",
                      "MD5OfBody": "eb61eead90e3b899c6bcbe27ac581660",
                      "MD5OfMessageAttributes": "0555d45dd028162bfa421759d09fcc5c",
                      "MessageAttributes": {
                        "binary": {
                          "BinaryValue": "AQID/w==",
                          "DataType": "Binary"
                        },
                        "count": {
                          "DataType": "Number",
                          "StringValue": "42"
                        },
                        "text": {
                          "DataType": "String",
                          "StringValue": "héllo"
                        }
                      },
                      "MessageId": "00000000-0000-4000-8000-000000000001",
                      "ReceiptHandle": "AQEBNRulKvcX2m7idi2wlSIhm/yMAxm+KsS2YOZIpKzKghLYAFuSRscMXVPONi9WMS6a+g8BdH8SZDiwEnNc/i9RjClmfL7tUeq8Cbyt35VXe3E6JKKDXBmfp1CLDagu9m61vfD0/PbYFnu7oyYxzzTy9ruxHfMovyjYfOHyzQdmFMeGazvIKHVPdgFz39Nopxn8c67rPgw/SNMYp5NlfYZ3sPsIvgLdTP4Fqvo7x/4GLWTBM+AK5VdPdFTPzLkTDHepIHz0GZ3SFC8drfARsaiRv5ZO3AvwMsrTaCsr1cv0YaNI5ows11olekzRWawt4MwPPj1231O0X9KrifVQvf9QhCbhyncaRECrpRWmLx+BOrYBO8Wv31+1HeZUI5fZM7Jli0sEH0jXtGBRIB8ymzsocAMuZU+8RE54wHKyyLEQ+0w="
                    }
                  ]
                }
                """
            ),
        )
    )
