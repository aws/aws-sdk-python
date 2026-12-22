from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Final

from smithy_python import model as _model
from smithy_python.dependencies import SMITHY_CORE, SMITHY_HTTP, Dependency
from smithy_python.integrations import ClientMode, CodegenIntegration
from smithy_python.symbols import TypeReference

if TYPE_CHECKING:
    from smithy_python.clients import ClientPlan, OperationPlan
    from smithy_python.generation import ClientSettings, GenerationContext

__all__ = ["S3HeadNotFoundIntegration", "S3IntegrationTestWorkersIntegration"]


class S3HeadNotFoundIntegration(CodegenIntegration):
    """S3's modeled NotFound for a 404 response to a HEAD request."""

    def matches(self, service: _model.ServiceShape) -> bool:
        trait = service.get_trait(_SERVICE)
        return isinstance(trait, Mapping) and trait.get("sdkId") == "S3"

    def operation_plugins(
        self, plan: ClientPlan, mode: ClientMode, operation: OperationPlan
    ) -> tuple[TypeReference, ...]:
        if _NOT_FOUND not in operation.operation.errors:
            return ()
        return (TypeReference(_PLUGIN, _module(plan.settings.import_name, mode)),)

    def write_files(
        self,
        context: GenerationContext[ClientSettings],
        plan: ClientPlan,
        modes: tuple[ClientMode, ClientMode],
    ) -> None:
        package = context.settings.import_name
        private = f"{package}._private.{_FILE}"
        interceptor = TypeReference(_INTERCEPTOR, private)
        writer = context.files.python_module(
            f"src/{package}/_private/{_FILE}.py", private
        )
        response_context = (_RESPONSE_CONTEXT, "[", _ANY, ", ", _REQUEST, ", ")
        writer.line(
            "class ", _INTERCEPTOR, "(", _INTERCEPTOR_BASE, "[", _ANY, ", ", _ANY,
            ", ", _REQUEST, ", ", _RESPONSE, "]):",
        )  # fmt: skip
        with writer.indent():
            writer.line('"""Raises NotFound for a 404 response to a HEAD request."""')
            writer.line()
            writer.line("def modify_before_deserialization(")
            with writer.indent():
                writer.line("self, context: ", *response_context, _RESPONSE, "]")
            writer.line(") -> ", _RESPONSE, ":")
            with writer.indent():
                writer.line("response = context.transport_response")
                # S3 can't send an error code in a HEAD response, which has no body.
                writer.line(
                    'if context.transport_request.method == "HEAD" '
                    "and response.status == 404:"
                )
                with writer.indent():
                    writer.line(
                        "raise ",
                        plan.symbols.type_reference(_NOT_FOUND),
                        '(response.reason or "Not Found")',
                    )
                writer.line("return response")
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


class S3IntegrationTestWorkersIntegration(CodegenIntegration):
    """pytest-xdist for S3's live integration tests, which `make test-integration` splits across workers."""

    def matches(self, service: _model.ServiceShape) -> bool:
        trait = service.get_trait(_SERVICE)
        return isinstance(trait, Mapping) and trait.get("sdkId") == "S3"

    def write_files(
        self,
        context: GenerationContext[ClientSettings],
        plan: ClientPlan,
        modes: tuple[ClientMode, ClientMode],
    ) -> None:
        context.dependencies.add(_PYTEST_XDIST)


def _module(package: str, mode: ClientMode) -> str:
    return f"{package}.{mode.directory.replace('/', '.')}{_FILE}"


_SERVICE: Final = _model.ShapeId("aws.api", "service")
_PYTEST_XDIST: Final = Dependency(
    package="pytest-xdist", specifier=">=3.9.0,<4.0.0", group="test"
)
_NOT_FOUND: Final = _model.ShapeId("com.amazonaws.s3", "NotFound")
_FILE: Final = "head_errors"
_PLUGIN: Final = "head_not_found_plugin"
_INTERCEPTOR: Final = "HeadNotFoundInterceptor"
_ANY: Final = TypeReference("Any", "typing")
_INTERCEPTOR_BASE: Final = TypeReference(
    "Interceptor", "smithy_core.interceptors", dependencies=(SMITHY_CORE,)
)
_RESPONSE_CONTEXT: Final = TypeReference(
    "ResponseContext", "smithy_core.interceptors", dependencies=(SMITHY_CORE,)
)
_REQUEST: Final = TypeReference(
    "HTTPRequest", "smithy_http.interfaces", dependencies=(SMITHY_HTTP,)
)
_RESPONSE: Final = TypeReference(
    "HTTPResponse", "smithy_http.interfaces", dependencies=(SMITHY_HTTP,)
)
