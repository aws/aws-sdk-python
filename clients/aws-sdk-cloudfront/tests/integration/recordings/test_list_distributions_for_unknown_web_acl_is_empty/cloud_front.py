# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("ListDistributionsByWebACLId")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "text/xml",
                "Content-Length": "215",
            },
            body=cleandoc(
                r"""
                <?xml version="1.0"?>
                <DistributionList xmlns="http://cloudfront.amazonaws.com/doc/2020-05-31/">
                  <Marker/>
                  <MaxItems>100</MaxItems>
                  <IsTruncated>false</IsTruncated>
                  <Quantity>0</Quantity>
                </DistributionList>
                """
            ),
        )
    )
