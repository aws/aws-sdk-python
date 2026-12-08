# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("GetMedicalScribeStream")
        .times(2)
        .respond_with(
            status_code=200,
            headers={
                ":status": "200",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
                "content-type": "application/x-amz-json-1.1",
                "content-length": "1136",
            },
            body=cleandoc(
                r"""
                {
                  "MedicalScribeStreamDetails": {
                    "ChannelDefinitions": null,
                    "EncryptionSettings": null,
                    "LanguageCode": "en-US",
                    "MediaEncoding": "pcm",
                    "MediaSampleRateHertz": 16000,
                    "MedicalScribeContextProvided": false,
                    "PostStreamAnalyticsResult": {
                      "ClinicalNoteGenerationResult": {
                        "AfterVisitSummaryOutputLocation": null,
                        "ClinicalNoteOutputLocation": null,
                        "FailureReason": null,
                        "Status": "IN_PROGRESS",
                        "TranscriptOutputLocation": null
                      }
                    },
                    "PostStreamAnalyticsSettings": {
                      "ClinicalNoteGenerationSettings": {
                        "NoteTemplate": "HISTORY_AND_PHYSICAL",
                        "OutputBucketName": "integ-test-transcribe-streaming-bucket-ed579a9036b3f7b7"
                      }
                    },
                    "ResourceAccessRoleArn": "arn:aws:iam::123456789012:role/integ-test-transcribe-streaming-role-ed579a9036b3f7b7",
                    "SessionId": "b973685f-d36d-8e41-fc39-66d4244708be",
                    "StreamCreatedAt": 1796762133.905,
                    "StreamEndedAt": 1796762142.043,
                    "StreamStatus": "COMPLETED",
                    "VocabularyFilterMethod": null,
                    "VocabularyFilterName": null,
                    "VocabularyName": null
                  }
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                ":status": "200",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
                "content-type": "application/x-amz-json-1.1",
                "content-length": "1517",
            },
            body=cleandoc(
                r"""
                {
                  "MedicalScribeStreamDetails": {
                    "ChannelDefinitions": null,
                    "EncryptionSettings": null,
                    "LanguageCode": "en-US",
                    "MediaEncoding": "pcm",
                    "MediaSampleRateHertz": 16000,
                    "MedicalScribeContextProvided": false,
                    "PostStreamAnalyticsResult": {
                      "ClinicalNoteGenerationResult": {
                        "AfterVisitSummaryOutputLocation": null,
                        "ClinicalNoteOutputLocation": "https://integ-test-transcribe-streaming-bucket-ed579a9036b3f7b7.s3.amazonaws.com/healthscribe-streaming/b973685f-d36d-8e41-fc39-66d4244708be/post-stream-analytics/clinical-notes/clinicalDoc.json",
                        "FailureReason": null,
                        "Status": "COMPLETED",
                        "TranscriptOutputLocation": "https://integ-test-transcribe-streaming-bucket-ed579a9036b3f7b7.s3.amazonaws.com/healthscribe-streaming/b973685f-d36d-8e41-fc39-66d4244708be/post-stream-analytics/clinical-notes/transcript.json"
                      }
                    },
                    "PostStreamAnalyticsSettings": {
                      "ClinicalNoteGenerationSettings": {
                        "NoteTemplate": "HISTORY_AND_PHYSICAL",
                        "OutputBucketName": "integ-test-transcribe-streaming-bucket-ed579a9036b3f7b7"
                      }
                    },
                    "ResourceAccessRoleArn": "arn:aws:iam::123456789012:role/integ-test-transcribe-streaming-role-ed579a9036b3f7b7",
                    "SessionId": "b973685f-d36d-8e41-fc39-66d4244708be",
                    "StreamCreatedAt": 1796762133.905,
                    "StreamEndedAt": 1796762142.043,
                    "StreamStatus": "COMPLETED",
                    "VocabularyFilterMethod": null,
                    "VocabularyFilterName": null,
                    "VocabularyName": null
                  }
                }
                """
            ),
        )
    )
