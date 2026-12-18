# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""The AWS SDK README, LICENSE and NOTICE of each generated client package."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import TYPE_CHECKING, Final

from smithy_python.exceptions import CodegenError
from smithy_python.integrations import ClientMode, CodegenIntegration
from smithy_python.model import ServiceShape

if TYPE_CHECKING:
    from smithy_python.clients import ClientPlan
    from smithy_python.generation import ClientSettings, GenerationContext

__all__ = ["AwsSdkPackageFilesIntegration"]


class AwsSdkPackageFilesIntegration(CodegenIntegration):
    """Writes the AWS SDK README, and the repository's LICENSE and NOTICE.

    :param legal_dir: The directory holding LICENSE and NOTICE. Defaults to the
        aws-sdk-python repository root.
    """

    def __init__(self, legal_dir: Path | None = None) -> None:
        self._legal_dir = legal_dir if legal_dir is not None else _REPO_ROOT

    def matches(self, service: ServiceShape) -> bool:
        return service.has_trait(_SERVICE_TRAIT)

    def readme(self, plan: ClientPlan, readme: str) -> str:
        del readme
        service = plan.selection.service
        if service is None:
            raise CodegenError("The AWS SDK README needs a service")
        package = plan.settings.package.replace("_", "-")
        docs_slug = package.removeprefix("aws-sdk-")
        return _README.format(
            title=service.title,
            package=package,
            docs_slug=docs_slug,
            sdk_id=_sdk_id(service),
        )

    def write_files(
        self,
        context: GenerationContext[ClientSettings],
        plan: ClientPlan,
        modes: tuple[ClientMode, ClientMode],
    ) -> None:
        del plan, modes
        for name in _LEGAL_FILES:
            path = self._legal_dir / name
            try:
                text = path.read_text()
            except OSError as error:
                raise CodegenError(f"Could not read {path}: {error}") from error
            context.files.text_file(name, text)


def _sdk_id(service: ServiceShape) -> str:
    trait = service.get_trait(_SERVICE_TRAIT)
    sdk_id = trait.get("sdkId") if isinstance(trait, Mapping) else None
    if not isinstance(sdk_id, str) or not sdk_id:
        raise CodegenError(f"Service {service.id} has no aws.api#service sdkId")
    return sdk_id


_SERVICE_TRAIT: Final = "aws.api#service"

# src/aws_sdk_codegen_integrations -> src -> python-integrations -> codegen -> repo.
_REPO_ROOT: Final = Path(__file__).resolve().parents[4]

_LEGAL_FILES: Final = ("LICENSE", "NOTICE")

_README: Final = """\
# {title} Client

The `{package}` package provides a client for making
requests to {title}.

> **Note:** This SDK is in Developer Preview. Breaking changes may occur prior
> to the release of version 4.0.0.

## Installation

```bash
python -m pip install {package}
```

## Documentation

- [API Reference](https://docs.aws.amazon.com/sdk-for-python/v4/reference/clients/{docs_slug}/) -
  the {sdk_id} client, available operations, and types.
- [Developer Guide](https://docs.aws.amazon.com/sdk-for-python/v4/guide/) -
  configuration, authentication, and usage of the AWS SDK for Python v4.
"""
