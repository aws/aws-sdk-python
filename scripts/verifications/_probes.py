# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""Runs the import probe over many modules, once per make run.

Every module still gets its own probe, which sees only what a fresh interpreter
importing that module would. ``_probe.py --fork`` runs one top-level package's
probes in children forked after the package's import, which every one of them
would run first anyway, and these batches run in parallel. Several checks read
the same reports: within one make run (``VERIFY_RUN``, which the Makefile sets
and sub-makes inherit), the first check to probe the verification venv saves
them for the rest, keyed by everything an import could read.
"""

import fcntl
import functools
import hashlib
import json
import os
import subprocess
import sys
import sysconfig
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from _common import PROBE, packages, run
from _common import probe as fresh_probe

RUN = "VERIFY_RUN"
# Set per make target or shell without changing what an import does.
_VOLATILE_ENV = frozenset(
    {
        "MAKEFLAGS",
        "MFLAGS",
        "MAKELEVEL",
        "MAKEOVERRIDES",
        "MAKE_TERMERR",
        "MAKE_TERMOUT",
        "OLDPWD",
        "PWD",
        "SHLVL",
        "_",
    }
)
_TIMEOUT = 300

type Report = dict[str, Any]


def jobs() -> int:
    """Worker count: ``VERIFY_JOBS``, else the CPUs this process may run on."""
    if requested := os.environ.get("VERIFY_JOBS"):
        return max(1, int(requested))
    count = os.cpu_count() or 4
    if hasattr(os, "sched_getaffinity"):
        count = min(count, len(os.sched_getaffinity(0)))
    return count


def probe(modules: Iterable[str], python: str = sys.executable) -> dict[str, Report]:
    """Imports each module as a fresh interpreter would and returns the probe reports."""
    return _probe_cached(tuple(modules), python)


@functools.cache
def _probe_cached(names: tuple[str, ...], python: str) -> dict[str, Report]:
    path = _saved(names, python)
    if path is None:
        return _probe_all(names, python)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.with_suffix(".lock").open("w") as lock:
        # Checks that run at once wait for one probe instead of each running it.
        fcntl.flock(lock, fcntl.LOCK_EX)
        if path.exists():
            return json.loads(path.read_text())
        reports = _probe_all(names, python)
        partial = path.with_suffix(".partial")
        partial.write_text(json.dumps(reports))
        partial.replace(path)
    for stale in path.parent.iterdir():
        if not stale.name.startswith(f"{os.environ[RUN]}-"):
            stale.unlink(missing_ok=True)
    return reports


def _saved(names: tuple[str, ...], python: str) -> Path | None:
    """Where this make run keeps these reports, or None outside a make run."""
    run_id = os.environ.get(RUN)
    if not run_id or python != sys.executable or "/" in run_id:
        return None
    key = hashlib.sha256()
    for part in (
        PROBE.read_bytes(),
        python.encode(),
        "\n".join(names).encode(),
        json.dumps(
            sorted((k, v) for k, v in os.environ.items() if k not in _VOLATILE_ENV)
        ).encode(),
    ):
        key.update(hashlib.sha256(part).digest())
    key.update(_tree_state())
    return Path(sys.prefix) / "probe-cache" / f"{run_id}-{key.hexdigest()[:32]}.json"


def _tree_state() -> bytes:
    """Every source file and installed distribution, by path, size and mtime."""
    state = hashlib.sha256()
    dirs = [p.src for p in packages()]
    dirs += [Path(sysconfig.get_paths()[k]) for k in ("purelib", "platlib")]
    for top in dict.fromkeys(dirs):
        for dirpath, dirnames, filenames in os.walk(top):
            dirnames[:] = sorted(d for d in dirnames if d != "__pycache__")
            for name in sorted(filenames):
                path = os.path.join(dirpath, name)
                try:
                    st = os.stat(path)
                except OSError:
                    continue
                state.update(f"{path}\0{st.st_size}\0{st.st_mtime_ns}\n".encode())
    return state.digest()


def _probe_all(names: tuple[str, ...], python: str) -> dict[str, Report]:
    roots = [str(p.src) for p in packages()]
    by_package: dict[str, list[str]] = {}
    for name in names:
        by_package.setdefault(name.split(".")[0], []).append(name)
    # Largest first, so no long batch starts last.
    batches = sorted(by_package.items(), key=lambda b: -len(b[1]))
    reports: dict[str, Report] = {}
    fresh: list[str] = []
    late: list[str] = []
    with ThreadPoolExecutor(max_workers=jobs()) as pool:
        for got, redo, timed_out in pool.map(
            lambda b: _batch(python, b[0], b[1], roots), batches
        ):
            reports.update(got)
            fresh.extend(redo)
            late.extend(timed_out)
    if late:
        raise subprocess.TimeoutExpired([python, str(PROBE), late[0], *roots], _TIMEOUT)
    if fresh:
        reports.update(fresh_probe(fresh, python))
    return {name: reports[name] for name in names}


def _batch(
    python: str, package: str, modules: list[str], roots: list[str]
) -> tuple[dict[str, Report], list[str], list[str]]:
    proc = run(
        [python, str(PROBE), "--fork", package, ",".join(modules), *roots],
        timeout=_TIMEOUT * len(modules) + 60,
    )
    try:
        result = json.loads(proc.stdout.strip().splitlines()[-1])
    except (IndexError, json.JSONDecodeError):
        result = None
    # The batch died before reporting, leaving at most a module's own output.
    if not isinstance(result, dict) or set(result) != {"reports", "fresh", "timeout"}:
        return {}, modules, []
    return result["reports"], result["fresh"], result["timeout"]
