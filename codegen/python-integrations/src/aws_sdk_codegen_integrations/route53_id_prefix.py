# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""Strips the resource-type prefix from Route 53 IDs.

Route 53 returns IDs such as ``/hostedzone/Z123``, but its operations take only
``Z123``. Route 53 clients apply a plugin whose interceptor strips everything up
to the last ``/`` from top-level input members that take a hosted zone, change
or delegation set ID, so an ID from one response can be passed to the next
request.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Final

from smithy_python.dependencies import SMITHY_CORE
from smithy_python.integrations import ClientMode, CodegenIntegration
from smithy_python.model import ServiceShape, ShapeId
from smithy_python.symbols import TypeReference

if TYPE_CHECKING:
    from smithy_python.clients import ClientPlan
    from smithy_python.generation import ClientSettings, GenerationContext

__all__ = ["Route53IdPrefixIntegration"]


class Route53IdPrefixIntegration(CodegenIntegration):
    """The ID prefix stripping of Route 53 clients."""

    def matches(self, service: ServiceShape) -> bool:
        trait = service.get_trait(_SERVICE_TRAIT)
        return isinstance(trait, Mapping) and trait.get("sdkId") == "Route 53"

    def client_plugins(
        self, plan: ClientPlan, mode: ClientMode, package: str
    ) -> tuple[TypeReference, ...]:
        del plan
        return (TypeReference(PLUGIN, _plugin_module(package, mode)),)

    def write_files(
        self,
        context: GenerationContext[ClientSettings],
        plan: ClientPlan,
        modes: tuple[ClientMode, ClientMode],
    ) -> None:
        package = context.settings.import_name
        interceptor_module = f"{package}._private.ids"
        writer = context.files.python_module(
            f"src/{interceptor_module.replace('.', '/')}.py", interceptor_module
        )
        writer.line("# The input members, by operation, that take a Route 53 ID.")
        writer.line("_ID_MEMBERS: dict[str, tuple[str, ...]] = {")
        with writer.indent():
            for operation, names in id_members(plan).items():
                quoted = ", ".join(f'"{name}"' for name in names)
                if len(names) == 1:
                    quoted += ","
                writer.line(f'"{operation}": ({quoted}),')
        writer.line("}")
        writer.line()
        writer.line()
        writer.line("class ", _INTERCEPTOR, "(", _INTERCEPTOR_BASE, "[", *_ANY4, "]):")
        with writer.indent():
            writer.line('"""Strips the resource-type prefix from Route 53 IDs.')
            writer.line()
            writer.line(
                "Route 53 returns IDs such as ``/hostedzone/Z123``, but takes only "
                "``Z123``, so"
            )
            writer.line(
                "an ID from one response can be passed as is to the next request."
            )
            writer.line('"""')
            writer.line()
            writer.line(
                "def modify_before_serialization(self, context: ",
                _INPUT_CONTEXT,
                "[",
                _ANY,
                "]) -> ",
                _ANY,
                ":",
            )
            with writer.indent():
                writer.line("request = context.request")
                writer.line("operation = context.properties.get(", _OPERATION, ")")
                writer.line("if operation is None:")
                with writer.indent():
                    writer.line("return request")
                writer.line("changes: dict[str, str] = {}")
                writer.line(
                    "for name in _ID_MEMBERS.get(operation.schema.id.name, ()):"
                )
                with writer.indent():
                    writer.line("value = getattr(request, name, None)")
                    writer.line('if isinstance(value, str) and "/" in value:')
                    with writer.indent():
                        writer.line('changes[name] = value.rsplit("/", 1)[-1]')
                writer.line(
                    "return ", _REPLACE, "(request, **changes) if changes else request"
                )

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


def id_members(plan: ClientPlan) -> dict[str, tuple[str, ...]]:
    """Map each operation's name to its top-level input members that take an ID.

    Members are given by their generated names. Nested members aren't stripped.
    """
    result: dict[str, tuple[str, ...]] = {}
    for operation in plan.operations:
        shape = plan.model.get_shape(operation.operation.input)
        names = tuple(
            plan.symbols.member_name(member.id)
            for member in shape.members.values()
            if member.target in ID_SHAPES
        )
        if names:
            result[operation.operation.id.name] = names
    return result


def _plugin_module(package: str, mode: ClientMode) -> str:
    return f"{package}.{mode.directory.replace('/', '.')}ids"


ID_SHAPES: Final = frozenset(
    {
        ShapeId("com.amazonaws.route53", "ResourceId"),
        # No member targets it today, since delegation set IDs target ResourceId,
        # but it stays in case the model adds one.
        ShapeId("com.amazonaws.route53", "DelegationSetId"),
        ShapeId("com.amazonaws.route53", "ChangeId"),
    }
)
"""The ID shapes whose prefix is stripped. TagResourceId is left alone."""

PLUGIN: Final = "strip_id_prefix_plugin"
"""The name of the plugin each mode's ``ids`` module defines."""

_SERVICE_TRAIT: Final = "aws.api#service"
_INTERCEPTOR: Final = "StripIdPrefixInterceptor"
_ANY: Final = TypeReference("Any", "typing")
_ANY4: Final = (_ANY, ", ", _ANY, ", ", _ANY, ", ", _ANY)
_REPLACE: Final = TypeReference("replace", "dataclasses")
_INTERCEPTOR_BASE: Final = TypeReference(
    "Interceptor", "smithy_core.interceptors", dependencies=(SMITHY_CORE,)
)
_INPUT_CONTEXT: Final = TypeReference(
    "InputContext", "smithy_core.interceptors", dependencies=(SMITHY_CORE,)
)
_OPERATION: Final = TypeReference(
    "OPERATION", "smithy_core.client", dependencies=(SMITHY_CORE,)
)
