from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import TYPE_CHECKING, Final

from smithy_python import model as _model
from smithy_python.integrations import ClientMode, CodegenIntegration

if TYPE_CHECKING:
    from smithy_python.clients import ClientPlan
    from smithy_python.generation import ClientSettings, GenerationContext

# Clients copy the repository root's LICENSE and NOTICE.
_REPO = Path(__file__).resolve().parents[4]
_LEGAL_FILES: Final = ("LICENSE", "NOTICE")
_SERVICE: Final = _model.ShapeId("aws.api", "service")
_TITLE: Final = _model.ShapeId("smithy.api", "title")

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

- [API Reference](https://docs.aws.amazon.com/sdk-for-python/v4/reference/clients/{slug}/) -
  the {sdk_id} client, available operations, and types.
- [Developer Guide](https://docs.aws.amazon.com/sdk-for-python/v4/guide/) -
  configuration, authentication, and usage of the AWS SDK for Python v4.
"""


class PackageFilesIntegration(CodegenIntegration):
    """The legal files and README of every AWS SDK client."""

    def matches(self, service: _model.ServiceShape) -> bool:
        return service.has_trait(_SERVICE)

    def write_files(
        self,
        context: GenerationContext[ClientSettings],
        plan: ClientPlan,
        modes: tuple[ClientMode, ClientMode],
    ) -> None:
        del plan, modes
        for name in _LEGAL_FILES:
            context.files.text_file(name, (_REPO / name).read_text())

    def readme(self, plan: ClientPlan, readme: str) -> str:
        del readme
        service = plan.selection.service
        assert service is not None  # noqa: S101 - client plans have a service
        title = service.get_trait(_TITLE)
        trait = service.get_trait(_SERVICE)
        sdk_id = trait.get("sdkId") if isinstance(trait, Mapping) else None
        package = plan.settings.package.replace("_", "-")
        return _README.format(
            title=title,
            package=package,
            slug=package.removeprefix("aws-sdk-"),
            sdk_id=sdk_id,
        )
