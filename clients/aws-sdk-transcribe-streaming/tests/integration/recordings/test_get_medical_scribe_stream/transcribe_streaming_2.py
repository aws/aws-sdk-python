# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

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
                "x-amzn-request-id": "00000000-0000-4000-8000-000000000005",
                "x-amzn-transcribe-session-id": "b973685f-d36d-8e41-fc39-66d4244708be",
                "x-amzn-transcribe-media-encoding": "pcm",
                "content-type": "application/vnd.amazon.eventstream",
            },
            body=b'\x00\x00\x00g\x00\x00\x00UU1\xd1O\x0b:event-type\x07\x00\x0fTranscriptEvent\r:content-type\x07\x00\x10application/json\r:message-type\x07\x00\x05event{}\x99I"\x9a\x00\x00\x03w\x00\x00\x00U\xb3E4c\x0b:event-type\x07\x00\x0fTranscriptEvent\r:content-type\x07\x00\x10application/json\r:message-type\x07\x00\x05event{"TranscriptSegment":{"BeginAudioTime":0.056,"Content":"Hello, this is an aud","EndAudioTime":1.326,"IsPartial":true,"Items":[{"BeginAudioTime":0.056,"Confidence":0.9985,"Content":"Hello","EndAudioTime":0.506,"Type":"pronunciation"},{"BeginAudioTime":0.506,"Content":",","EndAudioTime":0.506,"Type":"punctuation"},{"BeginAudioTime":0.596,"Confidence":0.9949,"Content":"this","EndAudioTime":0.726,"Type":"pronunciation"},{"BeginAudioTime":0.726,"Confidence":0.9999,"Content":"is","EndAudioTime":0.886,"Type":"pronunciation"},{"BeginAudioTime":0.886,"Confidence":0.9999,"Content":"an","EndAudioTime":1.046,"Type":"pronunciation"},{"BeginAudioTime":1.046,"Confidence":0.9999,"Content":"aud","EndAudioTime":1.326,"Type":"pronunciation"}],"SegmentId":"00000000-0000-4000-8000-000000000001"}}\xd8\x10\x87\xc3\x00\x00\x06\x02\x00\x00\x00U\xd2\xba\xcao\x0b:event-type\x07\x00\x0fTranscriptEvent\r:content-type\x07\x00\x10application/json\r:message-type\x07\x00\x05event{"TranscriptSegment":{"BeginAudioTime":0.056,"Content":"Hello, this is an audio file created using Amazon Poly.","EndAudioTime":3.526,"IsPartial":false,"Items":[{"BeginAudioTime":0.056,"Confidence":0.9985,"Content":"Hello","EndAudioTime":0.506,"Type":"pronunciation"},{"BeginAudioTime":0.506,"Content":",","EndAudioTime":0.506,"Type":"punctuation"},{"BeginAudioTime":0.596,"Confidence":0.9949,"Content":"this","EndAudioTime":0.726,"Type":"pronunciation"},{"BeginAudioTime":0.726,"Confidence":0.9999,"Content":"is","EndAudioTime":0.886,"Type":"pronunciation"},{"BeginAudioTime":0.886,"Confidence":0.9999,"Content":"an","EndAudioTime":1.046,"Type":"pronunciation"},{"BeginAudioTime":1.046,"Confidence":0.9999,"Content":"audio","EndAudioTime":1.406,"Type":"pronunciation"},{"BeginAudioTime":1.406,"Confidence":0.9998,"Content":"file","EndAudioTime":1.756,"Type":"pronunciation"},{"BeginAudioTime":1.756,"Confidence":0.9998,"Content":"created","EndAudioTime":2.126,"Type":"pronunciation"},{"BeginAudioTime":2.126,"Confidence":1.0,"Content":"using","EndAudioTime":2.396,"Type":"pronunciation"},{"BeginAudioTime":2.396,"Confidence":0.9999,"Content":"Amazon","EndAudioTime":2.966,"Type":"pronunciation"},{"BeginAudioTime":2.966,"Confidence":0.9861,"Content":"Poly","EndAudioTime":3.526,"Type":"pronunciation"},{"BeginAudioTime":3.526,"Content":".","EndAudioTime":3.526,"Type":"punctuation"}],"SegmentId":"00000000-0000-4000-8000-000000000002"}}t#\xbf\x8b\x00\x00\x00g\x00\x00\x00UU1\xd1O\x0b:event-type\x07\x00\x0fTranscriptEvent\r:content-type\x07\x00\x10application/json\r:message-type\x07\x00\x05event{}\x99I"\x9a\x00\x00\x03\xfa\x00\x00\x00U\xfa3@@\x0b:event-type\x07\x00\x0fTranscriptEvent\r:content-type\x07\x00\x10application/json\r:message-type\x07\x00\x05event{"TranscriptSegment":{"BeginAudioTime":3.816,"Content":"Use me to test the new Amaz","EndAudioTime":5.086,"IsPartial":true,"Items":[{"BeginAudioTime":3.816,"Confidence":0.9964,"Content":"Use","EndAudioTime":4.006,"Type":"pronunciation"},{"BeginAudioTime":4.006,"Confidence":0.9999,"Content":"me","EndAudioTime":4.136,"Type":"pronunciation"},{"BeginAudioTime":4.136,"Confidence":0.9999,"Content":"to","EndAudioTime":4.246,"Type":"pronunciation"},{"BeginAudioTime":4.246,"Confidence":1.0,"Content":"test","EndAudioTime":4.446,"Type":"pronunciation"},{"BeginAudioTime":4.446,"Confidence":0.9999,"Content":"the","EndAudioTime":4.606,"Type":"pronunciation"},{"BeginAudioTime":4.606,"Confidence":0.9994,"Content":"new","EndAudioTime":4.766,"Type":"pronunciation"},{"BeginAudioTime":4.766,"Confidence":0.9999,"Content":"Amaz","EndAudioTime":5.086,"Type":"pronunciation"}],"SegmentId":"00000000-0000-4000-8000-000000000003"}}\xc9\xfaZ\x00\x00\x00\x05\xb2\x00\x00\x00UD\xe9\xb0\xd5\x0b:event-type\x07\x00\x0fTranscriptEvent\r:content-type\x07\x00\x10application/json\r:message-type\x07\x00\x05event{"TranscriptSegment":{"BeginAudioTime":3.816,"Content":"Use me to test the new Amazon Transcribe streaming SDK.","EndAudioTime":7.046,"IsPartial":false,"Items":[{"BeginAudioTime":3.816,"Confidence":0.9964,"Content":"Use","EndAudioTime":4.006,"Type":"pronunciation"},{"BeginAudioTime":4.006,"Confidence":0.9999,"Content":"me","EndAudioTime":4.136,"Type":"pronunciation"},{"BeginAudioTime":4.136,"Confidence":0.9999,"Content":"to","EndAudioTime":4.246,"Type":"pronunciation"},{"BeginAudioTime":4.246,"Confidence":1.0,"Content":"test","EndAudioTime":4.446,"Type":"pronunciation"},{"BeginAudioTime":4.446,"Confidence":0.9999,"Content":"the","EndAudioTime":4.606,"Type":"pronunciation"},{"BeginAudioTime":4.606,"Confidence":0.9994,"Content":"new","EndAudioTime":4.766,"Type":"pronunciation"},{"BeginAudioTime":4.766,"Confidence":0.9999,"Content":"Amazon","EndAudioTime":5.366,"Type":"pronunciation"},{"BeginAudioTime":5.366,"Confidence":0.8748,"Content":"Transcribe","EndAudioTime":5.926,"Type":"pronunciation"},{"BeginAudioTime":5.926,"Confidence":0.9599,"Content":"streaming","EndAudioTime":6.376,"Type":"pronunciation"},{"BeginAudioTime":6.376,"Confidence":0.9994,"Content":"SDK","EndAudioTime":7.046,"Type":"pronunciation"},{"BeginAudioTime":7.046,"Content":".","EndAudioTime":7.046,"Type":"punctuation"}],"SegmentId":"00000000-0000-4000-8000-000000000004"}}k\xa3\xf4?',
        )
    )
    (
        controller.expect_operation("GetMedicalScribeStream")
        .times(1)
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
    )
