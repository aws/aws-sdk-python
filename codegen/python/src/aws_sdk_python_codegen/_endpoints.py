from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace
from types import MappingProxyType
from typing import Final

from smithy_python import model as _model
from smithy_python.integrations import CodegenIntegration
from smithy_python.selection import contained_operations

__all__ = ["S3BucketLabelIntegration", "S3ControlAccountIdIntegration"]


class S3BucketLabelIntegration(CodegenIntegration):
    """Strips the leading ``/{Bucket}`` from S3's operation URIs."""

    def matches(self, service: _model.ServiceShape) -> bool:
        return _sdk_id(service) == "S3"

    def preprocess_model(
        self, model: _model.Model, service: _model.ServiceShape
    ) -> _model.Model:
        # S3's rules place the bucket in the endpoint, so a path that also starts
        # with it would send it twice. Bucket keeps @httpLabel, which keeps it out
        # of the body, and the path serializer skips a label that isn't in the URI.
        replaced: dict[_model.ShapeId, _model.Shape] = {}
        for operation in contained_operations(model, service):
            http = operation.get_trait(_HTTP)
            if not isinstance(http, Mapping):
                continue
            uri = http.get("uri")
            if not isinstance(uri, str) or not _places_bucket(model, operation, uri):
                continue
            uri = uri.removeprefix(_BUCKET_LABEL)
            if not uri or uri.startswith("?"):
                uri = "/" + uri
            traits = {**operation.traits, _HTTP: MappingProxyType({**http, "uri": uri})}
            replaced[operation.id] = replace(operation, traits=MappingProxyType(traits))
        return _replace_shapes(model, replaced)


class S3ControlAccountIdIntegration(CodegenIntegration):
    """Removes S3 Control's ``{AccountId}.`` host prefix."""

    def matches(self, service: _model.ServiceShape) -> bool:
        return _sdk_id(service) == "S3 Control"

    def preprocess_model(
        self, model: _model.Model, service: _model.ServiceShape
    ) -> _model.Model:
        # The endpoint rules SEP requires it: the rules already place the account
        # ID in the host, so the request would carry it twice.
        replaced: dict[_model.ShapeId, _model.Shape] = {}
        for operation in contained_operations(model, service):
            endpoint = operation.get_trait(_ENDPOINT)
            if (
                isinstance(endpoint, Mapping)
                and endpoint.get("hostPrefix") == _ACCOUNT_ID_HOST_PREFIX
            ):
                traits = {k: v for k, v in operation.traits.items() if k != _ENDPOINT}
                replaced[operation.id] = replace(
                    operation, traits=MappingProxyType(traits)
                )
        return _replace_shapes(model, replaced)


def _sdk_id(service: _model.ServiceShape) -> object:
    trait = service.get_trait(_SERVICE)
    return trait.get("sdkId") if isinstance(trait, Mapping) else None


def _places_bucket(
    model: _model.Model, operation: _model.OperationShape, uri: str
) -> bool:
    if uri != _BUCKET_LABEL and not uri.startswith(
        (_BUCKET_LABEL + "/", _BUCKET_LABEL + "?")
    ):
        return False
    member = model.get_shape(operation.input).members.get(_BUCKET)
    return member is not None and member.has_trait(_CONTEXT_PARAM)


def _replace_shapes(
    model: _model.Model, replaced: Mapping[_model.ShapeId, _model.Shape]
) -> _model.Model:
    if not replaced:
        return model
    return _model.Model(
        smithy_version=model.smithy_version,
        metadata=model.metadata,
        shapes={**model.shapes, **replaced},
    )


_SERVICE: Final = _model.ShapeId("aws.api", "service")
_HTTP: Final = _model.ShapeId("smithy.api", "http")
_ENDPOINT: Final = _model.ShapeId("smithy.api", "endpoint")
_CONTEXT_PARAM: Final = _model.ShapeId("smithy.rules", "contextParam")
_BUCKET: Final = "Bucket"
_BUCKET_LABEL: Final = "/{Bucket}"
_ACCOUNT_ID_HOST_PREFIX: Final = "{AccountId}."
