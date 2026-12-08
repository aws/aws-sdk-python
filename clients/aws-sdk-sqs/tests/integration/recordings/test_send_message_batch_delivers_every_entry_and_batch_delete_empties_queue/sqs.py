# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("SendMessageBatch")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "1144",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "Successful": [
                    {
                      "Id": "entry-0",
                      "MD5OfMessageAttributes": "4bd7c7975782e4472e0c2d8fce168a4d",
                      "MD5OfMessageBody": "2c2f1edb5aac06c6c201d1fe8916de7d",
                      "MessageId": "00000000-0000-4000-8000-000000000001"
                    },
                    {
                      "Id": "entry-1",
                      "MD5OfMessageAttributes": "49bcccfb39cdb8eafccb123456789012",
                      "MD5OfMessageBody": "744d6dbfdbed0707e1db5a0d9967710f",
                      "MessageId": "00000000-0000-4000-8000-000000000002"
                    },
                    {
                      "Id": "entry-2",
                      "MD5OfMessageAttributes": "45b80c1373cf2070dfdac687b4035e69",
                      "MD5OfMessageBody": "9a396db400a9e9e1becc6f836bb14036",
                      "MessageId": "00000000-0000-4000-8000-000000000003"
                    },
                    {
                      "Id": "entry-3",
                      "MD5OfMessageAttributes": "ece53d41e152d5dc3fbce51778c4ddc3",
                      "MD5OfMessageBody": "bf6814b87c20f3d27783197fb41f53ff",
                      "MessageId": "00000000-0000-4000-8000-000000000004"
                    },
                    {
                      "Id": "entry-4",
                      "MD5OfMessageAttributes": "0510ed239e9bde536854f778bfad115f",
                      "MD5OfMessageBody": "ce53cc7e05847ba69fcb7a7b0cca14d1",
                      "MessageId": "00000000-0000-4000-8000-000000000005"
                    }
                  ]
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("ReceiveMessage")
        .times(3)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "1240",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "Messages": [
                    {
                      "Body": "body 0",
                      "MD5OfBody": "2c2f1edb5aac06c6c201d1fe8916de7d",
                      "MessageId": "00000000-0000-4000-8000-000000000001",
                      "ReceiptHandle": "AQEBrbaNCG+gbpjDaNS2P+YfWTNPGYQw4rV/bvsxPJM7UuqT3eWTQe2B1eweNEztIlZtInbMbgsZ0/YfVmdqi+oEd6N065EPKKRYWOt3N7UDwDH6qDvSkS3mF5UrMIZ2qUxoX11eucBffk0soPUZELSCBAFtnOhNvJQwDyUgWysoC7gMi7lPgg0Q3vStCWx3wwg9XIFDdliLY9ts2Fkwx0aawcfoxlXc5te5Ehl6z+1pXjrEdofwuAOznh+DKgT4Rppn4QwGPl64GuBZOl4EtHNSxiN60QyrZqrfrLMM3Ww6IL+qg/tLadMgB7D5F0xexDmS27Gl+z7pUqGIoKEXnHn3mh7cvJoLSTvRQP7499knVBNSXDpq2o0zr7DuiZsSKuPawv6zH6T4dboJ2/Sptb7LXmXwvPPz7bRS1Vz7JPeGm6Y="
                    },
                    {
                      "Body": "body 1",
                      "MD5OfBody": "744d6dbfdbed0707e1db5a0d9967710f",
                      "MessageId": "00000000-0000-4000-8000-000000000002",
                      "ReceiptHandle": "AQEBMnwDV1e5K8GWra5k+YIU4UTP3E9ayEkk5JjN9z0acOHjbJPE8wLC5DwHUDnLj/j7qlCE7QxuQzrRVIaVngqexSzjoos44yhysWRf8elKWaIdpxi6PY9RdlGtNd7W+96OgicicbrLis3bMqqE3/njqc8L0M4vlhJaXPbx9TDK8j1311gKhzpT4tcytK8JupHcrBUzlDHf6e/CGEqTv4IQh5iY09iSzR1CJJNfW0ZhQ5rgKa3jbraCI9GAn7fxHzjgeTzux89fe0edpFCbD8t809Zcwkq+7aqHZWeA811B/hKNb+w8xHrW0eFbdf63sg8Qy/P9tjVhjJeBGZp8CGhFKCPg2LMS1Wn8n99+nVu+yxd41vujbhkC3DdAq4DQ35l1reY6uKLlpen9TCQPbr/pz4DgS5u0+qImk0ne/555DBc="
                    }
                  ]
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "631",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "Messages": [
                    {
                      "Body": "body 4",
                      "MD5OfBody": "ce53cc7e05847ba69fcb7a7b0cca14d1",
                      "MessageId": "00000000-0000-4000-8000-000000000005",
                      "ReceiptHandle": "AQEBWmTNM7sXJIPLVvj52h1acv6kvmYlAUYc0FUf6ur3Djv7MEyanyUGoGBR2pvz0urTb2LwWTUHjT9q+uIXkySbqx2jKN92Jckd/GzwIlyK7v+LsXbWCpGagBy2QFD8AEvr6GsNhTEaI6hITL7rrE3jPlCIsod9pQTiQgU8hc0YSBV4t2F2XYqOsYQ2cLdlzS7x3Bpdh72CvIr7Hw6sbDJ5SmjGwglH5XSDyPWG0EtskvzFqTqMWOPbdwanvRbq9aPmLTmRUbkRkg3Blh/j/D/Wchf/k7W1tDOJ2U/Zv0FUf60ol75PrhZCa6/lbIMSspLKsnBkD5OfvISOFLgO8jvJKrxsPGAWrdFpXYH4DGIkgVBrKmPTmoYVynE8MOO0dYY/x6aKFNmIaAndwy1xyLdStTU8nlRbCd19raKigR8bTiQ="
                    }
                  ]
                }
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "1240",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "Messages": [
                    {
                      "Body": "body 2",
                      "MD5OfBody": "9a396db400a9e9e1becc6f836bb14036",
                      "MessageId": "00000000-0000-4000-8000-000000000003",
                      "ReceiptHandle": "AQEBghF8xs7LpAnkY8TkHBinKGlKFMZydMn/Ar9qT89AWCJ1k2JuFMFe5TfdD3MqKxOKaPLjeUEYg4w/sTZf8yI7C/PoEorw6b79Yc1yinylVRjcX/ORn/KORmD9a7SZYcJuM4fG5TEuBEKQYB8ZMhcQWzXaS3Mrn3xL7QeReowSyoO3he2CruKD2+8baq+5uMebhi5c/d1aUtQWnQenb85ojY9JOqkmuFqKD79lUlExi2oSO2i8Tlu+328KMEmb+iCoEOpxFfYCqXue+7CrnhPSRL3l2NlRIgVZKsxa1UlfMHq4wNzh4T8I+HprL9gLGeVS8euwNNnnPf3x6DvlpfJF3AbOLZm8TDTnlF1bZR7zQ2f/sTtQIqzrSMprzQ5HAYBP7z07sztKCyBXhGhqnzKF8WxKqqFWZzVLSofhHWscKJU="
                    },
                    {
                      "Body": "body 3",
                      "MD5OfBody": "bf6814b87c20f3d27783197fb41f53ff",
                      "MessageId": "00000000-0000-4000-8000-000000000004",
                      "ReceiptHandle": "AQEB/U6Mk5C2Y3KgXxtf3YPE1WlTfsSbJUZ62tSHbFz+qhQstaeh/XDlWQulEt1c2lfBgQ2nlfObh/bonyQALyd6ZyIUzxXIn6qSwyTeC6uBRdH+3TR04GT0zFBGsSl2UpIZyuNfen+UjSbOsy6KWyFAskIr33qnviytit+fSRUIaQ6T5RwPyHgZ3krCoAiZiddfpNiwSyz6vMR12jv62oOt344u8LpZHgr4D6UT02vmfXuCOKGTFrTfHHsO4ATSwZLMv7yCijR6COJL1GREiVbCX3IPMqEsiSxqSAczrfwxyWC866JuaQuDF48j/skp8kzlE1OuXg/e09zCQjBTVDf/n3xzDKHethgw3ZDrrbd9+IuqjMhqG2Scuj+P5bHMSE79gDdWRYdflQsIqvgAtuf7ToriSjGdEyhipCv9HZW8Gqw="
                    }
                  ]
                }
                """
            ),
        )
    )
    (
        controller.expect_operation("DeleteMessageBatch")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/x-amz-json-1.0",
                "Content-Length": "169",
                "connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "Successful": [
                    {
                      "Id": "0"
                    },
                    {
                      "Id": "1"
                    },
                    {
                      "Id": "3"
                    },
                    {
                      "Id": "4"
                    },
                    {
                      "Id": "2"
                    }
                  ]
                }
                """
            ),
        )
    )
