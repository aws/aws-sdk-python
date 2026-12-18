# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""Imports one module in this fresh interpreter and prints a JSON report of what happened.

``_probe.py <module> <roots>...`` probes one module. ``_probe.py --fork <package>
<module,...> <roots>...`` probes many modules of one top-level package: it
instruments itself exactly as for one module, imports the package, then forks a
child per module that imports that module and reports. A fresh ``import a.b.c``
imports ``a`` first, so each child runs the same program as a fresh probe of its
module, without paying again for interpreter start, instrumentation and the
package's own import. When the package import fails, or leaves threads or open
files a child would share, the batch asks for fresh probes instead. The last
stdout line is the JSON result.
"""

import atexit
import importlib
import json
import logging
import os
import signal
import socket
import sys
import sysconfig
import threading
import time
import traceback
import warnings
from typing import Any

_WATCHED_SIGNALS = [s for s in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP) if s]
# Matches the per-module timeout of a fresh probe.
_TIMEOUT = 300


def main() -> None:
    if sys.argv[1] == "--fork":
        package, modules, roots = sys.argv[2], sys.argv[3], tuple(sys.argv[4:])
        result = _serve(package, modules.split(","), roots)
    else:
        session = _Session(tuple(sys.argv[2:]))
        session.load(sys.argv[1])
        result = session.finish()
    sys.stdout.write("\n" + json.dumps(result) + "\n")


class _Session:
    """Instruments this process, imports modules into it, and reports what changed.

    Creating a session and calling ``finish`` are the whole probe; everything
    loaded in between is the import being measured.
    """

    def __init__(self, roots: tuple[str, ...]) -> None:
        effects: list[dict[str, Any]] = []
        self.effects = effects

        stdlib = sysconfig.get_paths()["stdlib"]

        def blame() -> str | None:
            """The first non-stdlib caller, when it is our code."""
            frame = sys._getframe(2)
            while frame is not None:
                filename = frame.f_code.co_filename
                if not (
                    filename.startswith((stdlib, "<frozen")) or filename == __file__
                ):
                    return (
                        f"{filename}:{frame.f_lineno}"
                        if filename.startswith(roots)
                        else None
                    )
                frame = frame.f_back
            return None

        environ_type = type(os.environ)
        original_getitem = environ_type.__getitem__
        original_setitem = environ_type.__setitem__
        original_contains = environ_type.__contains__

        def getitem(self: Any, key: str) -> Any:
            if (where := blame()) is not None:
                effects.append({"kind": "env-read", "detail": key, "where": where})
            return original_getitem(self, key)

        def setitem(self: Any, key: str, value: str) -> None:
            if (where := blame()) is not None:
                effects.append({"kind": "env-write", "detail": key, "where": where})
            original_setitem(self, key, value)

        def contains(self: Any, key: object) -> bool:
            if (where := blame()) is not None:
                effects.append({"kind": "env-read", "detail": str(key), "where": where})
            return original_contains(self, key)

        original_atexit = atexit.register

        def register(func: Any, *args: Any, **kwargs: Any) -> Any:
            effects.append(
                {
                    "kind": "atexit",
                    "detail": getattr(func, "__qualname__", repr(func)),
                    "where": blame(),
                }
            )
            return original_atexit(func, *args, **kwargs)

        environ_type.__getitem__ = getitem  # type: ignore[method-assign]
        environ_type.__setitem__ = setitem  # type: ignore[method-assign]
        environ_type.__contains__ = contains  # type: ignore[method-assign]
        atexit.register = register  # type: ignore[assignment]

        def uninstrument_environ() -> None:
            environ_type.__getitem__ = original_getitem  # type: ignore[method-assign]
            environ_type.__setitem__ = original_setitem  # type: ignore[method-assign]
            environ_type.__contains__ = original_contains  # type: ignore[method-assign]
            atexit.register = original_atexit  # type: ignore[assignment]

        self._uninstrument_environ = uninstrument_environ

        self.loggers_before = _logger_state()
        self.threads_before = {t.ident for t in threading.enumerate()}
        self.path_before = list(sys.path)
        self.meta_path_before = list(sys.meta_path)
        self.excepthook_before = sys.excepthook
        self.timeout_before = socket.getdefaulttimeout()
        self.signals_before = {s: signal.getsignal(s) for s in _WATCHED_SIGNALS}
        self.modules_before = set(sys.modules)

        self.original_filterwarnings = original_filterwarnings = warnings.filterwarnings
        self.original_simplefilter = original_simplefilter = warnings.simplefilter
        # A dependency's own filters are its business, not an effect of our import.
        third_party_filters: list[Any] = []
        self.third_party_filters = third_party_filters

        def attributed(original: Any) -> Any:
            def install(*args: Any, **kwargs: Any) -> None:
                before = list(warnings.filters)
                where = blame()
                original(*args, **kwargs)
                if where is None:
                    third_party_filters.extend(
                        f for f in warnings.filters if f not in before
                    )

            return install

        self.error: dict[str, Any] | None = None
        self.elapsed = 0.0
        self.recorder = warnings.catch_warnings(record=True)
        self.caught = self.recorder.__enter__()
        warnings.simplefilter("always")
        self.filters_before = list(warnings.filters)
        warnings.filterwarnings = attributed(original_filterwarnings)
        warnings.simplefilter = attributed(original_simplefilter)

    def load(self, module: str) -> None:
        """Imports ``module`` under instrumentation, recording any error."""
        start = time.perf_counter()
        try:
            importlib.import_module(module)
        except BaseException as e:
            self.error = _describe(e)
        self.elapsed += time.perf_counter() - start

    def finish(self) -> dict[str, Any]:
        """Removes the instrumentation and returns the report."""
        effects = self.effects
        warnings.filterwarnings = self.original_filterwarnings
        warnings.simplefilter = self.original_simplefilter
        filters_after = [
            f for f in warnings.filters if f not in self.third_party_filters
        ]
        self.recorder.__exit__(None, None, None)
        self._uninstrument_environ()

        loggers_before = self.loggers_before
        for name, state in _logger_state().items():
            if loggers_before.get(name) != state and state["handlers"]:
                effects.append(
                    {
                        "kind": "logging",
                        "detail": f"{name or 'root'}: {state}",
                        "where": None,
                    }
                )
        if logging.root.level != loggers_before.get("", {}).get(
            "level", logging.root.level
        ):
            effects.append(
                {"kind": "logging", "detail": "root level changed", "where": None}
            )
        for thread in threading.enumerate():
            if thread.ident not in self.threads_before:
                effects.append({"kind": "thread", "detail": thread.name, "where": None})
        if filters_after != self.filters_before:
            added = [str(f) for f in filters_after if f not in self.filters_before]
            effects.append(
                {"kind": "warnings-filter", "detail": "; ".join(added), "where": None}
            )
        if sys.path != self.path_before:
            effects.append({"kind": "sys.path", "detail": "modified", "where": None})
        if sys.meta_path != self.meta_path_before:
            effects.append(
                {"kind": "sys.meta_path", "detail": "modified", "where": None}
            )
        if sys.excepthook is not self.excepthook_before:
            effects.append({"kind": "excepthook", "detail": "replaced", "where": None})
        if socket.getdefaulttimeout() != self.timeout_before:
            effects.append(
                {"kind": "socket-timeout", "detail": "changed", "where": None}
            )
        for sig, handler in self.signals_before.items():
            if signal.getsignal(sig) != handler:
                effects.append(
                    {
                        "kind": "signal",
                        "detail": signal.Signals(sig).name,
                        "where": None,
                    }
                )

        return {
            "ok": self.error is None,
            "error": self.error,
            "seconds": self.elapsed,
            "new_modules": len(set(sys.modules) - self.modules_before),
            "warnings": [
                {
                    "category": w.category.__name__,
                    "message": str(w.message),
                    "where": f"{w.filename}:{w.lineno}",
                }
                for w in self.caught or []
            ],
            "side_effects": effects,
        }


def _serve(package: str, modules: list[str], roots: tuple[str, ...]) -> dict[str, Any]:
    """Probes ``modules``, all inside top-level ``package``, in children forked after importing it.

    Returns the reports, the modules that need a fresh probe, and the modules
    whose probe timed out. Every module needs a fresh probe when a forked child
    would not match a fresh process; a module whose child died before reporting
    does too, so the fresh probe reproduces its exact error.
    """
    result: dict[str, Any] = {"reports": {}, "fresh": [], "timeout": []}
    sys.argv[1:] = [package, *roots]
    fds_before = _open_fds()
    session = _Session(roots)
    session.load(package)
    # A child would share the parent's open files and lose its threads, and a
    # failed import would rerun in each child; a fresh process does neither.
    if (
        session.error is not None
        or _open_fds() != fds_before
        or _thread_count() != 1
        or threading.active_count() != 1
    ):
        result["fresh"] = modules
        return result
    # Whatever the parent records after the import would leak into later children.
    recorded = (len(session.effects), len(session.caught or []))
    for i, module in enumerate(modules):
        if (len(session.effects), len(session.caught or [])) != recorded:
            result["fresh"].extend(modules[i:])
            break
        sys.stdout.flush()
        sys.stderr.flush()
        read, write = os.pipe()
        pid = os.fork()
        if pid == 0:
            _child(session, module, roots, read, write)
        os.close(write)
        data = _read_until_eof(read, time.monotonic() + _TIMEOUT)
        os.close(read)
        if data is None:
            os.kill(pid, signal.SIGKILL)
            os.waitpid(pid, 0)
            result["timeout"].append(module)
            continue
        os.waitpid(pid, 0)
        try:
            result["reports"][module] = json.loads(data)
        except json.JSONDecodeError:
            result["fresh"].append(module)
    return result


def _child(
    session: _Session, module: str, roots: tuple[str, ...], read: int, write: int
) -> None:
    """Finishes the probe of ``module`` in a forked child, then exits as a fresh probe would."""
    status = 70
    try:
        os.close(read)
        sys.argv[1:] = [module, *roots]
        session.load(module)
        data = json.dumps(session.finish()).encode()
        while data:
            data = data[os.write(write, data) :]
        # A fresh probe's interpreter waits for non-daemon threads and runs atexit
        # handlers after printing its report. The pipe stays open until then, so
        # the parent's timeout covers both.
        shutdown = getattr(threading, "_shutdown", None)
        if shutdown is not None:
            shutdown()
        run_exitfuncs = getattr(atexit, "_run_exitfuncs", None)
        if run_exitfuncs is not None:
            run_exitfuncs()
        sys.stdout.flush()
        sys.stderr.flush()
        status = 0
    finally:
        os._exit(status)


def _read_until_eof(fd: int, deadline: float) -> bytes | None:
    """Reads ``fd`` until every writer closes it, or returns None at the deadline.

    Polls rather than importing ``select``, which would otherwise be loaded
    before every child's import and change its count of new modules.
    """
    os.set_blocking(fd, False)
    chunks: list[bytes] = []
    pause = 0.0005
    while True:
        try:
            chunk = os.read(fd, 1 << 16)
        except BlockingIOError:
            if time.monotonic() >= deadline:
                return None
            time.sleep(pause)
            pause = min(pause * 2, 0.002)
            continue
        if not chunk:
            return b"".join(chunks)
        chunks.append(chunk)
        pause = 0.0005


def _open_fds() -> set[str] | None:
    for path in ("/proc/self/fd", "/dev/fd"):
        try:
            return set(os.listdir(path))
        except OSError:
            continue
    return None


def _thread_count() -> int:
    """OS threads in this process, including any a native extension started."""
    try:
        return len(os.listdir("/proc/self/task"))
    except OSError:
        return threading.active_count()


def _logger_state() -> dict[str, dict[str, Any]]:
    state: dict[str, dict[str, Any]] = {
        "": {
            "level": logging.root.level,
            "handlers": [type(h).__name__ for h in logging.root.handlers],
        }
    }
    for name, logger in logging.Logger.manager.loggerDict.items():
        if isinstance(logger, logging.Logger):
            state[name] = {
                "level": logger.level,
                "handlers": [
                    type(h).__name__
                    for h in logger.handlers
                    if not isinstance(h, logging.NullHandler)
                ],
            }
    return state


def _describe(e: BaseException) -> dict[str, Any]:
    missing = None
    cursor: BaseException | None = e
    while cursor is not None:
        if isinstance(cursor, ModuleNotFoundError) and cursor.name:
            missing = cursor.name
            break
        cursor = cursor.__cause__ or cursor.__context__
    return {
        "type": type(e).__name__,
        "message": str(e),
        "missing": missing,
        "traceback": traceback.format_exception(e)[-3:],
    }


if __name__ == "__main__":
    main()
