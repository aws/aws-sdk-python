# Recorded by smithy_test. Review it for anything identifying before committing.
from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("StartMedicalScribeStream")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                ":status": "200",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
                "x-amzn-transcribe-language-code": "en-US",
                "x-amzn-transcribe-sample-rate": "16000",
                "x-amzn-request-id": "00000000-0000-4000-8000-000000000001",
                "x-amzn-transcribe-session-id": "00000000-0000-4000-8000-000000000002",
                "x-amzn-transcribe-media-encoding": "pcm",
                "content-type": "application/vnd.amazon.eventstream",
            },
            body=b'\x00\x00\x00\xd2\x00\x00\x00a\xac\xa2\xa2\x9e\x0f:exception-type\x07\x00\x13BadRequestException\r:content-type\x07\x00\x10application/json\r:message-type\x07\x00\texception{"Message":"The service was denied access when trying to assume the provided resourceAccessRole"}\xbeh\x9e\xb5',
        )
    )
