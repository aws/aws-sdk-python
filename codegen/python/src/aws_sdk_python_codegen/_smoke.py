from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace
from types import MappingProxyType
from typing import TYPE_CHECKING, Final

from smithy_python import model as _model
from smithy_python.integrations import ClientMode, CodegenIntegration
from smithy_python.selection import contained_operations
from smithy_python.symbols import TypeReference

if TYPE_CHECKING:
    from smithy_python.clients import ClientPlan
    from smithy_python.generation import ClientSettings, GenerationContext

__all__ = ["SmokeClientIntegration"]


class SmokeClientIntegration(CodegenIntegration):
    """The ``smoke_client`` fixture the generated smoke tests take."""

    def matches(self, service: _model.ServiceShape) -> bool:
        return service.has_trait(_SERVICE)

    def preprocess_model(
        self, model: _model.Model, service: _model.ServiceShape
    ) -> _model.Model:
        skipped = _SKIPPED.get(service.id)
        if not skipped:
            return model
        replaced: dict[_model.ShapeId, _model.Shape] = {}
        for operation in contained_operations(model, service):
            cases = operation.get_trait(_SMOKE_TESTS)
            if not isinstance(cases, tuple):
                continue
            kept = tuple(
                case
                for case in cases
                if not (isinstance(case, Mapping) and case.get("id") in skipped)
            )
            if len(kept) == len(cases):
                continue
            traits = {k: v for k, v in operation.traits.items() if k != _SMOKE_TESTS}
            if kept:
                traits[_SMOKE_TESTS] = kept
            replaced[operation.id] = replace(operation, traits=MappingProxyType(traits))
        if not replaced:
            return model
        return _model.Model(
            smithy_version=model.smithy_version,
            metadata=model.metadata,
            shapes={**model.shapes, **replaced},
        )

    def write_files(
        self,
        context: GenerationContext[ClientSettings],
        plan: ClientPlan,
        modes: tuple[ClientMode, ClientMode],
    ) -> None:
        if not any(
            operation.operation.get_trait(_SMOKE_TESTS) for operation in plan.operations
        ):
            return
        package = context.settings.import_name
        (aio,) = (mode for mode in modes if mode.is_async)
        client = TypeReference(aio.client, f"{package}.aio.client")
        writer = context.files.python_module(
            "tests/smoke/conftest.py", "tests.smoke.conftest"
        )
        writer.line("@", _FIXTURE)
        writer.line(
            "async def smoke_client() -> ", _ASYNC_ITERATOR, "[", _CALLABLE,
            "[..., ", _AWAITABLE, "[", client, "]]]:",
        )  # fmt: skip
        with writer.indent():
            # The client resolves its config from the environment and shared config
            # files, so a live run needs only the usual AWS settings.
            writer.line('"""Live clients, closed after the test."""')
            writer.line("clients: list[", client, "] = []")
            writer.line()
            writer.line("async def make(**fields: ", _ANY, ") -> ", client, ":")
            with writer.indent():
                writer.line("client = ", client, "(**fields)")
                writer.line("clients.append(client)")
                writer.line("return client")
            writer.line()
            writer.line("yield make")
            writer.line("for client in clients:")
            with writer.indent():
                writer.line("await client.close()")


_SERVICE: Final = _model.ShapeId("aws.api", "service")
_SMOKE_TESTS: Final = _model.ShapeId("smithy.test", "smokeTests")
# These expect AccessDeniedException, which needs a caller without s3tables
# permissions. With them the service returns ForbiddenException or NotFoundException.
_SKIPPED: Final[Mapping[_model.ShapeId, frozenset[str]]] = {
    _model.ShapeId("com.amazonaws.s3tables", "S3TableBuckets"): frozenset(
        {
            "DeleteStorageLensConfiguration_AccessDeniedException",
            "GetNamespace_AccessDeniedException",
            "GetStorageLensConfiguration_AccessDeniedException",
            "GetTable_AccessDeniedException",
            "GetTableArn_AccessDeniedException",
            "GetTableBucket_AccessDeniedException",
            "ListNamespaces_AccessDeniedException",
            "ListTables_AccessDeniedException",
        }
    ),
}
_FIXTURE: Final = TypeReference("fixture", "pytest")
_ANY: Final = TypeReference("Any", "typing")
_ASYNC_ITERATOR: Final = TypeReference("AsyncIterator", "collections.abc")
_AWAITABLE: Final = TypeReference("Awaitable", "collections.abc")
_CALLABLE: Final = TypeReference("Callable", "collections.abc")
