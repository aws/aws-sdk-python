from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace
from types import MappingProxyType
from typing import TYPE_CHECKING, Final

from smithy_python import model as _model
from smithy_python.dependencies import SMITHY_CORE, SMITHY_HTTP
from smithy_python.integrations import ClientMode, CodegenIntegration
from smithy_python.selection import contained_operations
from smithy_python.symbols import TypeReference

if TYPE_CHECKING:
    from smithy_python.clients import ClientPlan, OperationPlan
    from smithy_python.generation import ClientSettings, GenerationContext

__all__ = ["GlacierChecksumsIntegration", "GlacierDefaultsIntegration"]


class GlacierDefaultsIntegration(CodegenIntegration):
    """Glacier's ``-`` account ID default and API version header, as botocore's
    ``inject_account_id`` and ``add_glacier_version`` add."""

    def matches(self, service: _model.ServiceShape) -> bool:
        return _sdk_id(service) == "Glacier"

    def preprocess_model(
        self, model: _model.Model, service: _model.ServiceShape
    ) -> _model.Model:
        # The default lets callers leave the account ID out; the interceptor sends it.
        replaced: dict[_model.ShapeId, _model.Shape] = {}
        for operation in contained_operations(model, service):
            shape = model.get_shape(operation.input)
            member = shape.members.get(_ACCOUNT_ID)
            if member is None or member.has_trait(_DEFAULT):
                continue
            traits = MappingProxyType({**member.traits, _DEFAULT: _ANY_ACCOUNT})
            members = {**shape.members, _ACCOUNT_ID: replace(member, traits=traits)}
            replaced[shape.id] = replace(shape, members=MappingProxyType(members))
        if not replaced:
            return model
        return _model.Model(
            smithy_version=model.smithy_version,
            metadata=model.metadata,
            shapes={**model.shapes, **replaced},
        )

    def client_plugins(
        self, plan: ClientPlan, mode: ClientMode, package: str
    ) -> tuple[TypeReference, ...]:
        del plan
        return (TypeReference(_DEFAULTS_PLUGIN, _module(package, mode, _DEFAULTS)),)

    def write_files(
        self,
        context: GenerationContext[ClientSettings],
        plan: ClientPlan,
        modes: tuple[ClientMode, ClientMode],
    ) -> None:
        service = plan.selection.service
        assert service is not None and service.version  # noqa: S101
        package = context.settings.import_name
        private = f"{package}._private.{_DEFAULTS}"
        writer = context.files.python_module(
            f"src/{package}/_private/{_DEFAULTS}.py", private
        )
        writer.line(
            "class ", _DEFAULTS_INTERCEPTOR, "(", _INTERCEPTOR_BASE, "[", _ANY, ", ",
            _ANY, ", ", _REQUEST, ", ", _ANY, "]):",
        )  # fmt: skip
        with writer.indent():
            writer.line(
                '"""Sends the API version, and ``-`` for an unset account ID."""'
            )
            writer.line()
            writer.line(
                "def modify_before_serialization(self, context: ", _INPUT_CONTEXT,
                "[", _ANY, "]) -> ", _ANY, ":",
            )  # fmt: skip
            with writer.indent():
                writer.line("request = context.request")
                writer.line('if getattr(request, "account_id", "") is None:')
                with writer.indent():
                    writer.line(
                        "return ", _REPLACE, f'(request, account_id="{_ANY_ACCOUNT}")'
                    )
                writer.line("return request")
            writer.line()
            writer.line("def modify_before_retry_loop(")
            with writer.indent():
                writer.line(
                    "self, context: ", _REQUEST_CONTEXT, "[", _ANY, ", ", _REQUEST, "]"
                )
            writer.line(") -> ", _REQUEST, ":")
            with writer.indent():
                writer.line("request = context.transport_request")
                writer.line(f'if "{_VERSION_HEADER}" not in request.fields:')
                with writer.indent():
                    writer.line("request.fields.set_field(")
                    with writer.indent():
                        writer.line(
                            _FIELD,
                            f'(name="{_VERSION_HEADER}", values=["{service.version}"])',
                        )
                    writer.line(")")
                writer.line("return request")
        _write_plugins(
            context, modes, _DEFAULTS, _DEFAULTS_PLUGIN, _DEFAULTS_INTERCEPTOR
        )


class GlacierChecksumsIntegration(CodegenIntegration):
    """The payload hashes Glacier requires on uploads, as botocore's
    ``add_glacier_checksums`` adds."""

    def matches(self, service: _model.ServiceShape) -> bool:
        return _sdk_id(service) == "Glacier"

    def operation_plugins(
        self, plan: ClientPlan, mode: ClientMode, operation: OperationPlan
    ) -> tuple[TypeReference, ...]:
        if operation.operation.id not in _UPLOADS:
            return ()
        package = plan.settings.import_name
        return (TypeReference(_CHECKSUMS_PLUGIN, _module(package, mode, _CHECKSUMS)),)

    def write_files(
        self,
        context: GenerationContext[ClientSettings],
        plan: ClientPlan,
        modes: tuple[ClientMode, ClientMode],
    ) -> None:
        del plan
        package = context.settings.import_name
        private = f"{package}._private.{_CHECKSUMS}"
        writer = context.files.python_module(
            f"src/{package}/_private/{_CHECKSUMS}.py", private
        )
        writer.line("_CHUNK_SIZE = 1024 * 1024")
        writer.line()
        writer.line()
        writer.line(
            "class ", _CHECKSUMS_INTERCEPTOR, "(", _INTERCEPTOR_BASE, "[", _ANY, ", ",
            _ANY, ", ", _REQUEST, ", ", _ANY, "]):",
        )  # fmt: skip
        with writer.indent():
            writer.line('"""Sends the SHA-256 and SHA-256 tree hash of the payload."""')
            writer.line()
            writer.line("def modify_before_retry_loop(")
            with writer.indent():
                writer.line(
                    "self, context: ", _REQUEST_CONTEXT, "[", _ANY, ", ", _REQUEST, "]"
                )
            writer.line(") -> ", _REQUEST, ":")
            with writer.indent():
                writer.line("request = context.transport_request")
                writer.line("fields = request.fields")
                writer.line(
                    f'if "{_CONTENT_HEADER}" in fields and "{_TREE_HASH_HEADER}" in fields:'
                )
                with writer.indent():
                    writer.line("return request")
                writer.line("content_hash, tree_hash = _hashes(request.body)")
                for header, value in (
                    (_CONTENT_HEADER, "content_hash"),
                    (_TREE_HASH_HEADER, "tree_hash"),
                ):
                    writer.line(f'if "{header}" not in fields:')
                    with writer.indent():
                        writer.line(
                            "fields.set_field(",
                            _FIELD,
                            f'(name="{header}", values=[{value}]))',
                        )
                writer.line("return request")
        writer.line()
        writer.line()
        writer.line("def _hashes(body: ", _ANY, ") -> tuple[str, str]:")
        with writer.indent():
            writer.line("if isinstance(body, bytes | bytearray):")
            with writer.indent():
                writer.line("body = ", _BYTES_IO, "(body)")
            writer.line("if not _is_seekable(body):")
            with writer.indent():
                writer.line("raise ", _SMITHY_ERROR, "(")
                with writer.indent():
                    writer.line(
                        '"Glacier needs the SHA-256 hashes of the payload, which can only "'
                    )
                    writer.line(
                        'f"be read from bytes or a seekable file, not {type(body).__name__}."'
                    )
                writer.line(")")
            writer.line("content_hash = ", _SHA256, "()")
            writer.line("hashes: list[bytes] = []")
            writer.line("start = body.tell()")
            writer.line("try:")
            with writer.indent():
                writer.line("while chunk := body.read(_CHUNK_SIZE):")
                with writer.indent():
                    writer.line("content_hash.update(chunk)")
                    writer.line("hashes.append(", _SHA256, "(chunk).digest())")
            writer.line("finally:")
            with writer.indent():
                writer.line("body.seek(start)")
            writer.line("# The tree hash of an empty payload is the hash of no bytes.")
            writer.line("hashes = hashes or [content_hash.digest()]")
            writer.line("while len(hashes) > 1:")
            with writer.indent():
                writer.line("hashes = [")
                with writer.indent():
                    writer.line(
                        _SHA256,
                        '(b"".join(pair)).digest() if len(pair) == 2 else pair[0]',
                    )
                    writer.line("for pair in ", _BATCHED, "(hashes, 2)")
                writer.line("]")
            writer.line("return content_hash.hexdigest(), hashes[0].hex()")
        writer.line()
        writer.line()
        writer.line("def _is_seekable(body: ", _ANY, ") -> bool:")
        with writer.indent():
            writer.line('read = getattr(body, "read", None)')
            writer.line('seekable = getattr(body, "seekable", None)')
            writer.line(
                "if read is None or ", _IS_COROUTINE, "(read) or ",
                _IS_COROUTINE, "(seekable):",
            )  # fmt: skip
            with writer.indent():
                writer.line("return False")
            writer.line(
                'return hasattr(body, "seek") and (seekable is None or bool(seekable()))'
            )
        _write_plugins(
            context, modes, _CHECKSUMS, _CHECKSUMS_PLUGIN, _CHECKSUMS_INTERCEPTOR
        )


def _write_plugins(
    context: GenerationContext[ClientSettings],
    modes: tuple[ClientMode, ClientMode],
    file: str,
    plugin: str,
    interceptor: str,
) -> None:
    package = context.settings.import_name
    reference = TypeReference(interceptor, f"{package}._private.{file}")
    for mode in modes:
        module = _module(package, mode, file)
        writer = context.files.python_module(
            f"src/{module.replace('.', '/')}.py", module
        )
        config = TypeReference(
            mode.config, f"{package}.{mode.directory.replace('/', '.')}config"
        )
        writer.line("def ", plugin, "(config: ", config, ") -> None:")
        with writer.indent():
            writer.line("config.interceptors.append(", reference, "())")


def _sdk_id(service: _model.ServiceShape) -> object:
    trait = service.get_trait(_SERVICE)
    return trait.get("sdkId") if isinstance(trait, Mapping) else None


def _module(package: str, mode: ClientMode, file: str) -> str:
    return f"{package}.{mode.directory.replace('/', '.')}{file}"


_SERVICE: Final = _model.ShapeId("aws.api", "service")
_DEFAULT: Final = _model.ShapeId("smithy.api", "default")
# The operations that upload archive data, which Glacier checks against the hashes.
_UPLOADS: Final = frozenset(
    {
        _model.ShapeId("com.amazonaws.glacier", "UploadArchive"),
        _model.ShapeId("com.amazonaws.glacier", "UploadMultipartPart"),
    }
)
_ACCOUNT_ID: Final = "accountId"
# Glacier reads ``-`` as the account of the credentials that sign the request.
_ANY_ACCOUNT: Final = "-"
_VERSION_HEADER: Final = "x-amz-glacier-version"
_CONTENT_HEADER: Final = "x-amz-content-sha256"
_TREE_HASH_HEADER: Final = "x-amz-sha256-tree-hash"
_DEFAULTS: Final = "defaults"
_DEFAULTS_PLUGIN: Final = "glacier_defaults_plugin"
_DEFAULTS_INTERCEPTOR: Final = "GlacierDefaultsInterceptor"
_CHECKSUMS: Final = "checksums"
_CHECKSUMS_PLUGIN: Final = "glacier_checksums_plugin"
_CHECKSUMS_INTERCEPTOR: Final = "PayloadHashInterceptor"
_ANY: Final = TypeReference("Any", "typing")
_REPLACE: Final = TypeReference("replace", "dataclasses")
_BYTES_IO: Final = TypeReference("BytesIO", "io")
_SHA256: Final = TypeReference("sha256", "hashlib")
_BATCHED: Final = TypeReference("batched", "itertools")
_IS_COROUTINE: Final = TypeReference("iscoroutinefunction", "inspect")
_INTERCEPTOR_BASE: Final = TypeReference(
    "Interceptor", "smithy_core.interceptors", dependencies=(SMITHY_CORE,)
)
_INPUT_CONTEXT: Final = TypeReference(
    "InputContext", "smithy_core.interceptors", dependencies=(SMITHY_CORE,)
)
_REQUEST_CONTEXT: Final = TypeReference(
    "RequestContext", "smithy_core.interceptors", dependencies=(SMITHY_CORE,)
)
_SMITHY_ERROR: Final = TypeReference(
    "SmithyError", "smithy_core.exceptions", dependencies=(SMITHY_CORE,)
)
_FIELD: Final = TypeReference("Field", "smithy_http", dependencies=(SMITHY_HTTP,))
_REQUEST: Final = TypeReference(
    "HTTPRequest", "smithy_http.interfaces", dependencies=(SMITHY_HTTP,)
)
