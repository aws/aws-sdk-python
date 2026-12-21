from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Final

from smithy_python import model as _model
from smithy_python.dependencies import SMITHY_CORE
from smithy_python.integrations import ClientMode, CodegenIntegration
from smithy_python.symbols import TypeReference

if TYPE_CHECKING:
    from smithy_python.clients import ClientPlan
    from smithy_python.generation import ClientSettings, GenerationContext

__all__ = ["StsIdpCommunicationErrorIntegration"]


class StsIdpCommunicationErrorIntegration(CodegenIntegration):
    """Retries STS's IDPCommunicationError as a transient error."""

    def matches(self, service: _model.ServiceShape) -> bool:
        trait = service.get_trait(_SERVICE)
        return isinstance(trait, Mapping) and trait.get("sdkId") == "STS"

    def client_plugins(
        self, plan: ClientPlan, mode: ClientMode, package: str
    ) -> tuple[TypeReference, ...]:
        del plan
        return (TypeReference(_PLUGIN, _module(package, mode)),)

    def write_files(
        self,
        context: GenerationContext[ClientSettings],
        plan: ClientPlan,
        modes: tuple[ClientMode, ClientMode],
    ) -> None:
        del plan
        package = context.settings.import_name
        private = f"{package}._private.{_FILE}"
        interceptor = TypeReference(_INTERCEPTOR, private)
        writer = context.files.python_module(
            f"src/{package}/_private/{_FILE}.py", private
        )
        writer.line(
            "class ", _INTERCEPTOR, "(", _INTERCEPTOR_BASE, "[", _ANY, ", ", _ANY,
            ", ", _ANY, ", ", _ANY, "]):",
        )  # fmt: skip
        with writer.indent():
            writer.line('"""Marks IDPCommunicationError as safe to retry."""')
            writer.line()
            writer.line("def modify_before_attempt_completion(")
            with writer.indent():
                writer.line(
                    "self, context: ", _OUTPUT_CONTEXT, "[", _ANY, ", ", _ANY, ", ",
                    _ANY, ", ", _ANY, " | None]",
                )  # fmt: skip
            writer.line(") -> ", _ANY, " | Exception:")
            with writer.indent():
                writer.line("error = context.response")
                writer.line("if (")
                with writer.indent():
                    writer.line("isinstance(error, ", _CALL_ERROR, ")")
                    writer.line(
                        'and error.response_metadata.error_code == "IDPCommunicationError"'
                    )
                writer.line("):")
                with writer.indent():
                    writer.line("error.is_retry_safe = True")
                writer.line("return error")
        for mode in modes:
            module = _module(package, mode)
            writer = context.files.python_module(
                f"src/{module.replace('.', '/')}.py", module
            )
            config = TypeReference(
                mode.config, f"{package}.{mode.directory.replace('/', '.')}config"
            )
            writer.line("def ", _PLUGIN, "(config: ", config, ") -> None:")
            with writer.indent():
                writer.line("config.interceptors.append(", interceptor, "())")


def _module(package: str, mode: ClientMode) -> str:
    return f"{package}.{mode.directory.replace('/', '.')}{_FILE}"


_SERVICE: Final = _model.ShapeId("aws.api", "service")
_FILE: Final = "retries"
_PLUGIN: Final = "sts_retry_plugin"
_INTERCEPTOR: Final = "IDPCommunicationErrorInterceptor"
_ANY: Final = TypeReference("Any", "typing")
_INTERCEPTOR_BASE: Final = TypeReference(
    "Interceptor", "smithy_core.interceptors", dependencies=(SMITHY_CORE,)
)
_OUTPUT_CONTEXT: Final = TypeReference(
    "OutputContext", "smithy_core.interceptors", dependencies=(SMITHY_CORE,)
)
_CALL_ERROR: Final = TypeReference(
    "CallError", "smithy_core.exceptions", dependencies=(SMITHY_CORE,)
)
