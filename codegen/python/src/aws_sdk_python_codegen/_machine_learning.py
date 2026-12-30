from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Final

from smithy_python import model as _model
from smithy_python.dependencies import SMITHY_CORE, SMITHY_HTTP
from smithy_python.integrations import ClientMode, CodegenIntegration
from smithy_python.symbols import TypeReference

if TYPE_CHECKING:
    from smithy_python.clients import ClientPlan, OperationPlan
    from smithy_python.generation import ClientSettings, GenerationContext

__all__ = ["MachineLearningPredictEndpointIntegration"]


class MachineLearningPredictEndpointIntegration(CodegenIntegration):
    """Sends Predict to its ``PredictEndpoint``, as botocore's
    ``switch_host_machinelearning`` does."""

    def matches(self, service: _model.ServiceShape) -> bool:
        trait = service.get_trait(_SERVICE)
        return isinstance(trait, Mapping) and trait.get("sdkId") == "Machine Learning"

    def operation_plugins(
        self, plan: ClientPlan, mode: ClientMode, operation: OperationPlan
    ) -> tuple[TypeReference, ...]:
        if operation.operation.id != _PREDICT:
            return ()
        return (TypeReference(_PLUGIN, _module(plan.settings.import_name, mode)),)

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
            ", ", _REQUEST, ", ", _ANY, "]):",
        )  # fmt: skip
        with writer.indent():
            writer.line(
                '"""Sends the request to the host and scheme of PredictEndpoint."""'
            )
            writer.line()
            writer.line("def modify_before_signing(")
            with writer.indent():
                writer.line(
                    "self, context: ", _REQUEST_CONTEXT, "[", _ANY, ", ", _REQUEST, "]"
                )
            writer.line(") -> ", _REQUEST, ":")
            with writer.indent():
                writer.line("request = context.transport_request")
                writer.line(
                    'endpoint: str | None = getattr(context.request, "predict_endpoint", None)'
                )
                writer.line("if not endpoint:")
                with writer.indent():
                    writer.line("return request")
                writer.line("target = ", _URLSPLIT, "(endpoint)")
                writer.line("if not target.scheme or not target.hostname:")
                with writer.indent():
                    writer.line(
                        "raise ", _SMITHY_ERROR,
                        '(f"PredictEndpoint must be a URL, not {endpoint!r}.")',
                    )  # fmt: skip
                writer.line(
                    "# Retries reuse the original request, so it's copied, not changed."
                )
                writer.line("request = ", _COPY, "(request)")
                writer.line("request.destination = ", _URI, "(")
                with writer.indent():
                    writer.line("scheme=target.scheme,")
                    writer.line("host=target.hostname,")
                    writer.line("port=target.port,")
                    writer.line("path=request.destination.path,")
                    writer.line("query=request.destination.query,")
                writer.line(")")
                writer.line("return request")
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
_PREDICT: Final = _model.ShapeId("com.amazonaws.machinelearning", "Predict")
_FILE: Final = "predict_endpoint"
_PLUGIN: Final = "predict_endpoint_plugin"
_INTERCEPTOR: Final = "PredictEndpointInterceptor"
_ANY: Final = TypeReference("Any", "typing")
_COPY: Final = TypeReference("copy", "copy")
_URLSPLIT: Final = TypeReference("urlsplit", "urllib.parse")
_URI: Final = TypeReference("URI", "smithy_core", dependencies=(SMITHY_CORE,))
_INTERCEPTOR_BASE: Final = TypeReference(
    "Interceptor", "smithy_core.interceptors", dependencies=(SMITHY_CORE,)
)
_REQUEST_CONTEXT: Final = TypeReference(
    "RequestContext", "smithy_core.interceptors", dependencies=(SMITHY_CORE,)
)
_SMITHY_ERROR: Final = TypeReference(
    "SmithyError", "smithy_core.exceptions", dependencies=(SMITHY_CORE,)
)
_REQUEST: Final = TypeReference(
    "HTTPRequest", "smithy_http.interfaces", dependencies=(SMITHY_HTTP,)
)
