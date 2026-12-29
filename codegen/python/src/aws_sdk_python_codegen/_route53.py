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

__all__ = ["Route53IdPrefixIntegration"]


class Route53IdPrefixIntegration(CodegenIntegration):
    """Strips the resource-type prefix from Route 53 IDs in requests, as botocore's
    ``fix_route53_ids`` does."""

    def matches(self, service: _model.ServiceShape) -> bool:
        trait = service.get_trait(_SERVICE)
        return isinstance(trait, Mapping) and trait.get("sdkId") == "Route 53"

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
        package = context.settings.import_name
        private = f"{package}._private.{_FILE}"
        interceptor = TypeReference(_INTERCEPTOR, private)
        writer = context.files.python_module(
            f"src/{package}/_private/{_FILE}.py", private
        )
        writer.line("# The input members, by operation, that take a Route 53 ID.")
        writer.line("_ID_MEMBERS: dict[str, tuple[str, ...]] = {")
        with writer.indent():
            for operation, names in _id_members(plan).items():
                members = "".join(f'"{name}", ' for name in names).strip()
                writer.line(f'"{operation}": ({members}),')
        writer.line("}")
        writer.line()
        writer.line()
        writer.line("class ", _INTERCEPTOR, "(", _INTERCEPTOR_BASE, "[", _ANY, ", ", _ANY, ", ", _ANY, ", ", _ANY, "]):")  # fmt: skip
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


def _id_members(plan: ClientPlan) -> dict[str, list[str]]:
    # Like botocore, nested members aren't stripped.
    result: dict[str, list[str]] = {}
    for operation in plan.operations:
        shape = plan.model.get_shape(operation.operation.input)
        names = [
            plan.symbols.member_name(member.id)
            for member in shape.members.values()
            if member.target in _ID_SHAPES
        ]
        if names:
            result[operation.operation.id.name] = names
    return dict(sorted(result.items()))


def _module(package: str, mode: ClientMode) -> str:
    return f"{package}.{mode.directory.replace('/', '.')}{_FILE}"


_SERVICE: Final = _model.ShapeId("aws.api", "service")
# No member targets DelegationSetId today, since delegation set IDs target
# ResourceId, but it stays in case the model adds one. Like every other SDK, this
# leaves TagResourceId alone.
_ID_SHAPES: Final = frozenset(
    _model.ShapeId("com.amazonaws.route53", name)
    for name in ("ResourceId", "DelegationSetId", "ChangeId")
)
_FILE: Final = "ids"
_PLUGIN: Final = "strip_id_prefix_plugin"
_INTERCEPTOR: Final = "StripIdPrefixInterceptor"
_ANY: Final = TypeReference("Any", "typing")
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
