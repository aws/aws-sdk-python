# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("DescribeVoices")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Content-Type": "application/json",
                "Content-Length": "14766",
                "Connection": "keep-alive",
            },
            body=cleandoc(
                r"""
                {
                  "NextToken": null,
                  "Voices": [
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Isabelle",
                      "LanguageCode": "fr-BE",
                      "LanguageName": "Belgian French",
                      "Name": "Isabelle",
                      "SupportedEngines": [
                        "generative",
                        "neural"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Danielle",
                      "LanguageCode": "en-US",
                      "LanguageName": "US English",
                      "Name": "Danielle",
                      "SupportedEngines": [
                        "generative",
                        "long-form",
                        "neural"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Sabrina",
                      "LanguageCode": "de-CH",
                      "LanguageName": "Swiss Standard German",
                      "Name": "Sabrina",
                      "SupportedEngines": [
                        "generative",
                        "neural"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Joanna",
                      "LanguageCode": "en-US",
                      "LanguageName": "US English",
                      "Name": "Joanna",
                      "SupportedEngines": [
                        "generative",
                        "neural",
                        "standard"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Ruth",
                      "LanguageCode": "en-US",
                      "LanguageName": "US English",
                      "Name": "Ruth",
                      "SupportedEngines": [
                        "generative",
                        "long-form",
                        "neural"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Lupe",
                      "LanguageCode": "es-US",
                      "LanguageName": "US Spanish",
                      "Name": "Lupe",
                      "SupportedEngines": [
                        "generative",
                        "neural",
                        "standard"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Jasmine",
                      "LanguageCode": "en-SG",
                      "LanguageName": "Singaporean English",
                      "Name": "Jasmine",
                      "SupportedEngines": [
                        "generative",
                        "neural"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Camila",
                      "LanguageCode": "pt-BR",
                      "LanguageName": "Brazilian Portuguese",
                      "Name": "Camila",
                      "SupportedEngines": [
                        "generative",
                        "neural",
                        "standard"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Ewa",
                      "LanguageCode": "pl-PL",
                      "LanguageName": "Polish",
                      "Name": "Ewa",
                      "SupportedEngines": [
                        "generative",
                        "standard"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Ola",
                      "LanguageCode": "pl-PL",
                      "LanguageName": "Polish",
                      "Name": "Ola",
                      "SupportedEngines": [
                        "generative",
                        "neural"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Lisa",
                      "LanguageCode": "nl-BE",
                      "LanguageName": "Belgian Dutch",
                      "Name": "Lisa",
                      "SupportedEngines": [
                        "generative",
                        "neural"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Laura",
                      "LanguageCode": "nl-NL",
                      "LanguageName": "Dutch",
                      "Name": "Laura",
                      "SupportedEngines": [
                        "generative",
                        "neural"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Seoyeon",
                      "LanguageCode": "ko-KR",
                      "LanguageName": "Korean",
                      "Name": "Seoyeon",
                      "SupportedEngines": [
                        "generative",
                        "neural",
                        "standard"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Bianca",
                      "LanguageCode": "it-IT",
                      "LanguageName": "Italian",
                      "Name": "Bianca",
                      "SupportedEngines": [
                        "generative",
                        "neural",
                        "standard"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Lea",
                      "LanguageCode": "fr-FR",
                      "LanguageName": "French",
                      "Name": "Léa",
                      "SupportedEngines": [
                        "generative",
                        "neural",
                        "standard"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Celine",
                      "LanguageCode": "fr-FR",
                      "LanguageName": "French",
                      "Name": "Céline",
                      "SupportedEngines": [
                        "generative",
                        "standard"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Gabrielle",
                      "LanguageCode": "fr-CA",
                      "LanguageName": "Canadian French",
                      "Name": "Gabrielle",
                      "SupportedEngines": [
                        "generative",
                        "neural"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Mia",
                      "LanguageCode": "es-MX",
                      "LanguageName": "Mexican Spanish",
                      "Name": "Mia",
                      "SupportedEngines": [
                        "generative",
                        "neural",
                        "standard"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Lucia",
                      "LanguageCode": "es-ES",
                      "LanguageName": "Castilian Spanish",
                      "Name": "Lucia",
                      "SupportedEngines": [
                        "generative",
                        "neural",
                        "standard"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Salli",
                      "LanguageCode": "en-US",
                      "LanguageName": "US English",
                      "Name": "Salli",
                      "SupportedEngines": [
                        "generative",
                        "neural",
                        "standard"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Male",
                      "Id": "Matthew",
                      "LanguageCode": "en-US",
                      "LanguageName": "US English",
                      "Name": "Matthew",
                      "SupportedEngines": [
                        "generative",
                        "neural",
                        "standard"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Aria",
                      "LanguageCode": "en-NZ",
                      "LanguageName": "New Zealand English",
                      "Name": "Aria",
                      "SupportedEngines": [
                        "generative",
                        "neural"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Ayanda",
                      "LanguageCode": "en-ZA",
                      "LanguageName": "South African English",
                      "Name": "Ayanda",
                      "SupportedEngines": [
                        "generative",
                        "neural"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Male",
                      "Id": "Brian",
                      "LanguageCode": "en-GB",
                      "LanguageName": "British English",
                      "Name": "Brian",
                      "SupportedEngines": [
                        "generative",
                        "neural",
                        "standard"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Amy",
                      "LanguageCode": "en-GB",
                      "LanguageName": "British English",
                      "Name": "Amy",
                      "SupportedEngines": [
                        "generative",
                        "neural",
                        "standard"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Male",
                      "Id": "Russell",
                      "LanguageCode": "en-AU",
                      "LanguageName": "Australian English",
                      "Name": "Russell",
                      "SupportedEngines": [
                        "generative",
                        "standard"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Olivia",
                      "LanguageCode": "en-AU",
                      "LanguageName": "Australian English",
                      "Name": "Olivia",
                      "SupportedEngines": [
                        "generative",
                        "neural"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Vicki",
                      "LanguageCode": "de-DE",
                      "LanguageName": "German",
                      "Name": "Vicki",
                      "SupportedEngines": [
                        "generative",
                        "neural",
                        "standard"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Hannah",
                      "LanguageCode": "de-AT",
                      "LanguageName": "Austrian German",
                      "Name": "Hannah",
                      "SupportedEngines": [
                        "generative",
                        "neural"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Male",
                      "Id": "Stephen",
                      "LanguageCode": "en-US",
                      "LanguageName": "US English",
                      "Name": "Stephen",
                      "SupportedEngines": [
                        "generative",
                        "neural"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": [
                        "hi-IN"
                      ],
                      "Gender": "Female",
                      "Id": "Kajal",
                      "LanguageCode": "en-IN",
                      "LanguageName": "Indian English",
                      "Name": "Kajal",
                      "SupportedEngines": [
                        "generative",
                        "neural"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Suvi",
                      "LanguageCode": "fi-FI",
                      "LanguageName": "Finnish",
                      "Name": "Suvi",
                      "SupportedEngines": [
                        "generative",
                        "neural"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Niamh",
                      "LanguageCode": "en-IE",
                      "LanguageName": "Irish English",
                      "Name": "Niamh",
                      "SupportedEngines": [
                        "generative",
                        "neural"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Male",
                      "Id": "Kenneth",
                      "LanguageCode": "en-US",
                      "LanguageName": "US English",
                      "Name": "Kenneth",
                      "SupportedEngines": [
                        "generative"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Male",
                      "Id": "Nate",
                      "LanguageCode": "en-US",
                      "LanguageName": "US English",
                      "Name": "Nate",
                      "SupportedEngines": [
                        "generative"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Tiffany",
                      "LanguageCode": "en-US",
                      "LanguageName": "US English",
                      "Name": "Tiffany",
                      "SupportedEngines": [
                        "generative"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Male",
                      "Id": "Daniel",
                      "LanguageCode": "de-DE",
                      "LanguageName": "German",
                      "Name": "Daniel",
                      "SupportedEngines": [
                        "generative",
                        "neural"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Male",
                      "Id": "Liam",
                      "LanguageCode": "fr-CA",
                      "LanguageName": "Canadian French",
                      "Name": "Liam",
                      "SupportedEngines": [
                        "generative",
                        "neural"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Male",
                      "Id": "Pedro",
                      "LanguageCode": "es-US",
                      "LanguageName": "US Spanish",
                      "Name": "Pedro",
                      "SupportedEngines": [
                        "generative",
                        "neural"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Male",
                      "Id": "Sergio",
                      "LanguageCode": "es-ES",
                      "LanguageName": "Castilian Spanish",
                      "Name": "Sergio",
                      "SupportedEngines": [
                        "generative",
                        "neural"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Male",
                      "Id": "Andres",
                      "LanguageCode": "es-MX",
                      "LanguageName": "Mexican Spanish",
                      "Name": "Andrés",
                      "SupportedEngines": [
                        "generative",
                        "neural"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Male",
                      "Id": "Remi",
                      "LanguageCode": "fr-FR",
                      "LanguageName": "French",
                      "Name": "Rémi",
                      "SupportedEngines": [
                        "generative",
                        "neural"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Male",
                      "Id": "Lennart",
                      "LanguageCode": "de-DE",
                      "LanguageName": "German",
                      "Name": "Lennart",
                      "SupportedEngines": [
                        "generative"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Tina",
                      "LanguageCode": "de-DE",
                      "LanguageName": "German",
                      "Name": "Tina",
                      "SupportedEngines": [
                        "generative"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Male",
                      "Id": "Carlos",
                      "LanguageCode": "es-US",
                      "LanguageName": "US Spanish",
                      "Name": "Carlos",
                      "SupportedEngines": [
                        "generative"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Ambre",
                      "LanguageCode": "fr-FR",
                      "LanguageName": "French",
                      "Name": "Ambre",
                      "SupportedEngines": [
                        "generative"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Male",
                      "Id": "Florian",
                      "LanguageCode": "fr-FR",
                      "LanguageName": "French",
                      "Name": "Florian",
                      "SupportedEngines": [
                        "generative"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Beatrice",
                      "LanguageCode": "it-IT",
                      "LanguageName": "Italian",
                      "Name": "Beatrice",
                      "SupportedEngines": [
                        "generative"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Male",
                      "Id": "Lorenzo",
                      "LanguageCode": "it-IT",
                      "LanguageName": "Italian",
                      "Name": "Lorenzo",
                      "SupportedEngines": [
                        "generative"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Male",
                      "Id": "Hyunduk",
                      "LanguageCode": "ko-KR",
                      "LanguageName": "Korean",
                      "Name": "Hyunduk",
                      "SupportedEngines": [
                        "generative"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Female",
                      "Id": "Carolina",
                      "LanguageCode": "pt-BR",
                      "LanguageName": "Brazilian Portuguese",
                      "Name": "Carolina",
                      "SupportedEngines": [
                        "generative"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Male",
                      "Id": "Leo",
                      "LanguageCode": "pt-BR",
                      "LanguageName": "Brazilian Portuguese",
                      "Name": "Leo",
                      "SupportedEngines": [
                        "generative"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": [
                        "hi-IN"
                      ],
                      "Gender": "Male",
                      "Id": "Arjun",
                      "LanguageCode": "en-IN",
                      "LanguageName": "Indian English",
                      "Name": "Arjun",
                      "SupportedEngines": [
                        "generative"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": [
                        "hi-IN"
                      ],
                      "Gender": "Female",
                      "Id": "Kiara",
                      "LanguageCode": "en-IN",
                      "LanguageName": "Indian English",
                      "Name": "Kiara",
                      "SupportedEngines": [
                        "generative"
                      ]
                    },
                    {
                      "AdditionalLanguageCodes": null,
                      "Gender": "Male",
                      "Id": "Curtis",
                      "LanguageCode": "en-AU",
                      "LanguageName": "Australian English",
                      "Name": "Curtis",
                      "SupportedEngines": [
                        "generative"
                      ]
                    }
                  ]
                }
                """
            ),
        )
    )
