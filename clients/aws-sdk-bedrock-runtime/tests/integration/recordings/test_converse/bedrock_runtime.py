# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("Converse")
        .times(1)
        .respond_with(
            status_code=200,
            headers={
                "Content-Type": "application/json",
                "Content-Length": "1728",
                "Connection": "keep-alive",
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
            },
            body=cleandoc(
                r"""
                {
                  "metrics": {
                    "latencyMs": 3565
                  },
                  "output": {
                    "message": {
                      "content": [
                        {
                          "text": "The Python programming language was created by **Guido van Rossum**. \n\n### Key Details:\n\n- **Creator**: **Guido van Rossum**\n- **First Released**: **February 1991**\n- **First Version**: **Python 0.9.0**\n\nGuido van Rossum began working on Python in the late 1980s while working at the **Centrum Wiskunde & Informatica (CWI)** in the Netherlands. He was looking for a language that would allow for quick development of scripts and tools, and he wanted something more powerful and easier to use than shell scripting languages like Bash, and more robust and coherent than languages like Perl.\n\n### Why \"Python\"?\nGuido van Rossum named the language **Python** after the British comedy group **Monty Python**, not after the snake. He was a big fan of their work.\n\n### Legacy\nGuido van Rossum remained a central figure in the Python community for many years, often referred to as the **\"Benevolent Dictator For Life\" (BDFL)** — a role in which he made final decisions about the language's direction. He stepped down from this role in 2018.\n\nIn 2020, van Rossum left Python Software Foundation and joined **Beaver Software**, but he remains an influential figure in programming language design.\n\n### Fun Fact:\nPython 1.0 was released in **January 1994**, and it introduced **classes**. Later versions introduced many now-famous features like garbage collection, modules, and exceptions."
                        }
                      ],
                      "role": "assistant"
                    }
                  },
                  "stopReason": "end_turn",
                  "usage": {
                    "inputTokens": 53,
                    "outputTokens": 311,
                    "serverToolUsage": {},
                    "totalTokens": 364
                  }
                }
                """
            ),
        )
    )
