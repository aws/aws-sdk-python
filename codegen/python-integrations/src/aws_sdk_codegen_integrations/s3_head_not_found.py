# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""Raises ``NotFound`` for a 404 response to an S3 HEAD request.

S3 can't send an error code in a HEAD response, which has no body. S3 operations
that model ``NotFound`` apply a plugin whose interceptor raises it for a 404.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Final

from smithy_python.dependencies import SMITHY_CORE, SMITHY_HTTP
from smithy_python.integrations import ClientMode, CodegenIntegration
from smithy_python.model import ServiceShape, ShapeId
from smithy_python.symbols import TypeReference

if TYPE_CHECKING:
    from smithy_python.clients import ClientPlan, OperationPlan
    from smithy_python.generation import ClientSettings, GenerationContext

__all__ = ["S3HeadNotFoundIntegration"]


class S3HeadNotFoundIntegration(CodegenIntegration):
    """The ``NotFound`` error for S3 HEAD requests that get a 404."""

    def matches(self, service: ServiceShape) -> bool:
        if not service.has_trait(_SERVICE_TRAIT):
            return False
        trait = service.get_trait(_SERVICE_TRAIT)
        return isinstance(trait, Mapping) and trait.get("sdkId") == "S3"

    def operation_plugins(
        self, plan: ClientPlan, mode: ClientMode, operation: OperationPlan
    ) -> tuple[TypeReference, ...]:
        if NOT_FOUND not in operation.operation.errors:
            return ()
        return (TypeReference(PLUGIN, _plugin_module(plan.settings.import_name, mode)),)

    def write_files(
        self,
        context: GenerationContext[ClientSettings],
        plan: ClientPlan,
        modes: tuple[ClientMode, ClientMode],
    ) -> None:
        if not any(NOT_FOUND in o.operation.errors for o in plan.operations):
            return
        package = context.settings.import_name
        interceptor_module = f"{package}._private.head_errors"
        writer = context.files.python_module(
            f"src/{interceptor_module.replace('.', '/')}.py", interceptor_module
        )
        not_found = TypeReference(
            plan.symbols.declaration_name(NOT_FOUND), f"{package}.models"
        )
        writer.line(
            "class ",
            _INTERCEPTOR,
            "(",
            _INTERCEPTOR_BASE,
            "[",
            _ANY,
            ", ",
            _ANY,
            ", ",
            _HTTP_REQUEST,
            ", ",
            _HTTP_RESPONSE,
            "]):",
        )
        with writer.indent():
            writer.line('"""Raises NotFound for a 404 response to a HEAD request."""')
            writer.line()
            writer.line("def modify_before_deserialization(")
            with writer.indent():
                writer.line(
                    "self, context: ",
                    _RESPONSE_CONTEXT,
                    "[",
                    _ANY,
                    ", ",
                    _HTTP_REQUEST,
                    ", ",
                    _HTTP_RESPONSE,
                    "]",
                )
            writer.line(") -> ", _HTTP_RESPONSE, ":")
            with writer.indent():
                writer.line("response = context.transport_response")
                writer.line(
                    'if context.transport_request.method == "HEAD" '
                    "and response.status == 404:"
                )
                with writer.indent():
                    writer.line("raise ", not_found, '(response.reason or "Not Found")')
                writer.line("return response")

        interceptor = TypeReference(_INTERCEPTOR, interceptor_module)
        for mode in modes:
            module = _plugin_module(package, mode)
            plugin_writer = context.files.python_module(
                f"src/{module.replace('.', '/')}.py", module
            )
            config = TypeReference(
                mode.config, f"{package}.{mode.directory.replace('/', '.')}config"
            )
            plugin_writer.line("def ", PLUGIN, "(config: ", config, ") -> None:")
            with plugin_writer.indent():
                plugin_writer.line("config.interceptors.append(", interceptor, "())")


def _plugin_module(package: str, mode: ClientMode) -> str:
    return f"{package}.{mode.directory.replace('/', '.')}head_errors"


NOT_FOUND: Final = ShapeId("com.amazonaws.s3", "NotFound")
"""The error the interceptor raises, which an operation must model to get it."""

PLUGIN: Final = "head_not_found_plugin"
"""The name of the plugin each mode's ``head_errors`` module defines."""

_SERVICE_TRAIT: Final = "aws.api#service"
_INTERCEPTOR: Final = "HeadNotFoundInterceptor"
_ANY: Final = TypeReference("Any", "typing")
_INTERCEPTOR_BASE: Final = TypeReference(
    "Interceptor", "smithy_core.interceptors", dependencies=(SMITHY_CORE,)
)
_RESPONSE_CONTEXT: Final = TypeReference(
    "ResponseContext", "smithy_core.interceptors", dependencies=(SMITHY_CORE,)
)
_HTTP_REQUEST: Final = TypeReference(
    "HTTPRequest", "smithy_http.interfaces", dependencies=(SMITHY_HTTP,)
)
_HTTP_RESPONSE: Final = TypeReference(
    "HTTPResponse", "smithy_http.interfaces", dependencies=(SMITHY_HTTP,)
)
