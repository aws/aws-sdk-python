# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
# pyright: strict, reportPrivateUsage=false

"""Lets smithy_test record and play back the AWS event streams of async clients.

A prototype that patches smithy_test's private recording transport. Importing this
module applies the patch.
"""

import io
from collections.abc import Callable
from typing import Any

from smithy_aws_event_stream.events import Event, EventMessage
from smithy_core.aio.client import AsyncClient
from smithy_core.aio.types import AsyncBytesProvider, AsyncBytesReader
from smithy_core.aio.utils import close_async, read_streaming_blob_async
from smithy_http import HTTPResponse
from smithy_http.interfaces import HTTPRequest, HTTPRequestConfiguration
from smithy_test._private.errors import HTTPRecordError
from smithy_test._private.http_mock import CURRENT_OPERATION
from smithy_test._private.http_record import ResponseLog
from smithy_test.aio import http_record

_EVENT_STREAM = "application/vnd.amazon.eventstream"


def scrub_event_stream(log: ResponseLog, data: bytes) -> bytes:
    """Scrub the text of each complete message, then encode it again with new CRCs."""
    source = io.BytesIO(data)
    messages: list[bytes] = []
    while (event := Event.decode(source)) is not None:
        message = event.message
        headers = {
            name: log._scrubber.text(value) if isinstance(value, str) else value
            for name, value in message.headers.items()
        }
        messages.append(
            EventMessage(headers=headers, payload=_scrub_payload(log, message)).encode()
        )
    return b"".join(messages)


class _RecordedEventStream:
    """Passes a response's event stream to the client and keeps what it read."""

    def __init__(
        self, source: Any, on_end: Callable[[bytes], None], operation: str
    ) -> None:
        self._source = source
        self._on_end = on_end
        self._operation = operation
        self._data = bytearray()
        self._ended = False

    async def read(self, size: int = -1) -> bytes:
        data = await self._source.read(size)
        self._data += data
        if not data and size != 0:
            self.end()
        return data

    async def close(self) -> None:
        self.end()
        await close_async(self._source)

    def end(self) -> None:
        if self._ended:
            return
        self._ended = True
        # The stream ends outside the call that opened it, so the log needs its name.
        token = CURRENT_OPERATION.set(self._operation)
        try:
            self._on_end(bytes(self._data))
        finally:
            CURRENT_OPERATION.reset(token)


async def _send(
    self: Any,
    request: HTTPRequest,
    *,
    request_config: HTTPRequestConfiguration | None = None,
) -> HTTPResponse:
    if self._inner is None:
        raise HTTPRecordError("The recording transport has no transport to send with.")
    log: ResponseLog = self._log
    log.learn(_header_values(request))
    response = await self._inner.send(request, request_config=request_config)
    headers = [
        (field.name, value)
        for field in response.fields
        if field.kind == "header"
        for value in field.values
    ]
    if _is_event_stream(headers):
        operation = CURRENT_OPERATION.get() or ""

        def record(data: bytes) -> None:
            log.add(response.status, headers, scrub_event_stream(log, data))

        stream = _RecordedEventStream(response.body, record, operation)
        _pending(self).append(stream)
        return HTTPResponse(
            status=response.status,
            fields=response.fields,
            body=stream,
            reason=response.reason,
        )
    if isinstance(request.body, AsyncBytesProvider):
        raise HTTPRecordError("Event stream requests can't be recorded.")
    log.check(headers)
    data = await read_streaming_blob_async(response.body)
    await close_async(response.body)
    log.add(response.status, headers, data)
    return HTTPResponse(
        status=response.status,
        fields=response.fields,
        body=AsyncBytesReader(data),
        reason=response.reason,
    )


def _write(self: Any, path: Any) -> None:
    # A stream the client didn't read to its end is kept as far as it was read.
    for stream in _pending(self._transport):
        stream.end()
    _original_write(self, path)


def _pending(transport: Any) -> list[_RecordedEventStream]:
    streams: list[_RecordedEventStream] | None = getattr(
        transport, "_event_streams", None
    )
    if streams is None:
        streams = []
        transport._event_streams = streams
    return streams


def _scrub_payload(log: ResponseLog, message: EventMessage) -> bytes:
    try:
        text = message.payload.decode("utf-8")
    except UnicodeDecodeError:
        return message.payload
    return log._scrubber.text(text).encode("utf-8")


def _is_event_stream(headers: list[tuple[str, str]]) -> bool:
    return any(
        name.lower() == "content-type" and value.startswith(_EVENT_STREAM)
        for name, value in headers
    )


def _header_values(request: HTTPRequest) -> list[tuple[str, str]]:
    return [(f.name, v) for f in request.fields if f.kind == "header" for v in f.values]


async def _prepare_call(
    self: Any, input: Any, operation: Any, *args: Any, **kwargs: Any
) -> Any:
    # CAUTION: streaming operations skip the _invoke that smithy_test tracks, so the
    # name is set here and stays set for the rest of the calling task.
    CURRENT_OPERATION.set(operation.schema.id.name)
    return await _original_prepare_call(self, input, operation, *args, **kwargs)


_original_write = http_record.AsyncHTTPRecorder.write
_original_prepare_call: Callable[..., Any] = getattr(AsyncClient, "_prepare_call")  # noqa: B009
http_record._AsyncRecordingTransport.send = _send  # type: ignore[method-assign]
http_record.AsyncHTTPRecorder.write = _write  # type: ignore[method-assign]
AsyncClient._prepare_call = _prepare_call  # type: ignore[method-assign]
