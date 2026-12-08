# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("StartMedicalScribeListeningSession")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                ":status": "200",
                "server": "awselb/2.0",
                "content-type": "application/vnd.amazon.eventstream",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
                "x-amzn-medscribe-session-id": "51b95931-1819-303f-2f16-5cce75928634",
                "x-amzn-medscribe-media-encoding": "pcm",
                "x-amzn-request-id": "00000000-0000-4000-8000-000000000011",
                "x-amzn-medscribe-language-code": "en-US",
                "x-amzn-medscribe-sample-rate": "16000",
                "x-amzn-medscribe-domain-id": "dom-uiqls66enux2xdjnh94dt",
                "x-amzn-medscribe-subscription-id": "sub-nV85XTDWNWv8kmqiKJVTs",
            },
            body=b'\x00\x00\x00g\x00\x00\x00UU1\xd1O\x0b:event-type\x07\x00\x0ftranscriptEvent\r:content-type\x07\x00\x10application/json\r:message-type\x07\x00\x05event{}\x82\x0e\x19G\x00\x00\x01\x1b\x00\x00\x00U\xa2O\x0f$\x0b:event-type\x07\x00\x0ftranscriptEvent\r:content-type\x07\x00\x10application/json\r:message-type\x07\x00\x05event{"transcriptSegment":{"audioBeginOffset":0.0,"audioEndOffset":0.64,"channelId":"ch_0","content":"Good morning.","isPartial":false,"segmentId":"00000000-0000-4000-8000-000000000001"}}\xb1e\x1f{\x00\x00\x01!\x00\x00\x00UI\xde\xaf\x03\x0b:event-type\x07\x00\x0ftranscriptEvent\r:content-type\x07\x00\x10application/json\r:message-type\x07\x00\x05event{"transcriptSegment":{"audioBeginOffset":1.24,"audioEndOffset":1.96,"channelId":"ch_0","content":"Tell me what brings","isPartial":true,"segmentId":"00000000-0000-4000-8000-000000000002"}}xah\xc1\x00\x00\x010\x00\x00\x00U\x14^\x111\x0b:event-type\x07\x00\x0ftranscriptEvent\r:content-type\x07\x00\x10application/json\r:message-type\x07\x00\x05event{"transcriptSegment":{"audioBeginOffset":1.24,"audioEndOffset":2.68,"channelId":"ch_0","content":"Tell me what brings you in today?","isPartial":false,"segmentId":"00000000-0000-4000-8000-000000000003"}}\xa9p\x827\x00\x00\x01\x14\x00\x00\x00U \x1f\x98\xf5\x0b:event-type\x07\x00\x0ftranscriptEvent\r:content-type\x07\x00\x10application/json\r:message-type\x07\x00\x05event{"transcriptSegment":{"audioBeginOffset":3.67,"audioEndOffset":4.07,"channelId":"ch_0","content":"I have","isPartial":true,"segmentId":"00000000-0000-4000-8000-000000000004"}}\x8e\xa4\x8cS\x00\x00\x01/\x00\x00\x00U\xf6\xee\x11b\x0b:event-type\x07\x00\x0ftranscriptEvent\r:content-type\x07\x00\x10application/json\r:message-type\x07\x00\x05event{"transcriptSegment":{"audioBeginOffset":3.75,"audioEndOffset":5.0299997,"channelId":"ch_0","content":"I have had a sore throat and","isPartial":true,"segmentId":"00000000-0000-4000-8000-000000000005"}}\xef\xd9\xcd\xf6\x00\x00\x01<\x00\x00\x00U\xd1\xae\xfc0\x0b:event-type\x07\x00\x0ftranscriptEvent\r:content-type\x07\x00\x10application/json\r:message-type\x07\x00\x05event{"transcriptSegment":{"audioBeginOffset":3.75,"audioEndOffset":5.99,"channelId":"ch_0","content":"I have had a sore throat and a low fever since","isPartial":true,"segmentId":"00000000-0000-4000-8000-000000000006"}}\x17\xe0\xbc\xc0\x00\x00\x01M\x00\x00\x00U\x15\x1c5O\x0b:event-type\x07\x00\x0ftranscriptEvent\r:content-type\x07\x00\x10application/json\r:message-type\x07\x00\x05event{"transcriptSegment":{"audioBeginOffset":3.75,"audioEndOffset":6.4700003,"channelId":"ch_0","content":"I have had a sore throat and a low fever since yesterday.","isPartial":false,"segmentId":"00000000-0000-4000-8000-000000000007"}}kk\x05\x17\x00\x00\x01\x16\x00\x00\x00UZ\xdf\xcb\x95\x0b:event-type\x07\x00\x0ftranscriptEvent\r:content-type\x07\x00\x10application/json\r:message-type\x07\x00\x05event{"transcriptSegment":{"audioBeginOffset":7.5099998,"audioEndOffset":7.83,"channelId":"ch_0","content":"Any","isPartial":true,"segmentId":"00000000-0000-4000-8000-000000000008"}}\x1c\xc0\xbd\xca\x00\x00\x01\'\x00\x00\x00U\xc6\x9eZ\xa3\x0b:event-type\x07\x00\x0ftranscriptEvent\r:content-type\x07\x00\x10application/json\r:message-type\x07\x00\x05event{"transcriptSegment":{"audioBeginOffset":7.59,"audioEndOffset":8.87,"channelId":"ch_0","content":"Any cough or trouble swab","isPartial":true,"segmentId":"00000000-0000-4000-8000-000000000009"}}\xd7\x8c\x17\xd9\x00\x00\x01/\x00\x00\x00U\xf6\xee\x11b\x0b:event-type\x07\x00\x0ftranscriptEvent\r:content-type\x07\x00\x10application/json\r:message-type\x07\x00\x05event{"transcriptSegment":{"audioBeginOffset":7.59,"audioEndOffset":9.19,"channelId":"ch_0","content":"Any cough or trouble swallowing,","isPartial":false,"segmentId":"00000000-0000-4000-8000-000000000010"}}\x8e\xed\xe0\xc4',
        )
    )
    (
        controller.expect_operation("GetMedicalScribeListeningSession")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                ":status": "200",
                "content-type": "application/json",
                "content-length": "1371",
                "x-amzn-requestid": "RECORDED-REQUEST-ID",
            },
            body=cleandoc(
                r"""
                {
                  "medicalScribeListeningSessionDetails": {
                    "channelDefinitions": null,
                    "domainId": null,
                    "encounterContextProvided": true,
                    "languageCode": "en-US",
                    "mediaEncoding": "pcm",
                    "mediaSampleRateHertz": 16000,
                    "medicalCodingContextProvided": false,
                    "postStreamActionResult": {
                      "clinicalNoteGenerationResult": {
                        "afterVisitSummaryResult": {
                          "failureReason": null,
                          "outputLocation": null,
                          "status": null
                        },
                        "noteResult": {
                          "failureReason": null,
                          "outputLocation": null,
                          "status": null
                        },
                        "transcriptResult": {
                          "failureReason": null,
                          "outputLocation": null,
                          "status": null
                        }
                      },
                      "medicalCodeGenerationResult": null
                    },
                    "postStreamActionSettings": {
                      "clinicalNoteGenerationSettings": {
                        "noteTemplateSettings": {
                          "managedTemplate": {
                            "templateType": "HISTORY_AND_PHYSICAL"
                          }
                        }
                      },
                      "medicalCodeGenerationSettings": null,
                      "outputS3Uri": "s3://integ-test-connecthealth-bucket-4705b16215bd8919/clinical-notes/"
                    },
                    "sessionId": "51b95931-1819-303f-2f16-5cce75928634",
                    "streamCreationTime": 1796762101.835,
                    "streamEndTime": 1796762111.216,
                    "streamStatus": "COMPLETED",
                    "subscriptionId": null
                  }
                }
                """
            ),
        )
    )
