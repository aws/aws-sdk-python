#!/usr/bin/env python
# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""Ensures every symbol in each package's public API is fully typed.

Shipping ``py.typed`` promises customers that our public API is typed. Pyright's
strict mode on our own sources doesn't verify that promise: inferred return
types, unannotated public attributes and partially unknown types type-check
internally but show up as ``Unknown`` in a customer's editor and type checker.
``pyright --verifytypes`` measures the public surface the way a consumer sees it.

It only resolves installed (non-editable) packages, so the wheels are built and
installed into a temporary venv first.
"""

import json
import os
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from _common import (
    Finding,
    built_wheels,
    main,
    make_venv,
    packages,
    run,
    runtime_modules,
)

_SHOWN_PER_PACKAGE = 20

# The path findings point at, and the module or package they cover.
type _Target = tuple[Path, str]


def check() -> list[Finding]:
    targets = _targets()
    pyright = str(Path(sys.executable).parent / "pyright")
    with tempfile.TemporaryDirectory(prefix="type-completeness-") as tmp:
        work = Path(tmp)
        venv = work / "venv"
        make_venv(venv, *map(str, built_wheels()))

        def one(root: Path) -> list[Finding]:
            proc = run(
                [
                    pyright,
                    "--verifytypes",
                    root.name,
                    "--ignoreexternal",
                    "--outputjson",
                ],
                cwd=work,
                env={
                    "VIRTUAL_ENV": str(venv),
                    "PATH": f"{venv / 'bin'}:{os.environ['PATH']}",
                },
            )
            return _report(targets[root], proc.stdout, proc.stderr)

        # Largest first, so the slowest roots don't start last and hold up the run.
        roots = sorted(targets, key=_source_size, reverse=True)
        with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as pool:
            found = dict(zip(roots, pool.map(one, roots), strict=True))
    return [f for root in targets for f in found[root]]


def _targets() -> dict[Path, list[_Target]]:
    """Each package root, or each public non-model-data module of a client, by package root.

    Pyright verifies each root once, and each of its targets is reported from that run.
    """
    targets: dict[Path, list[_Target]] = {}
    for package in packages():
        if package.dir.parent.name != "clients":
            for r in package.roots:
                targets[package.src / r] = [(package.src / r, r)]
            continue
        mine = [m for m in runtime_modules() if m.package is package]
        data = [m.name for m in mine if m.model_data]
        # A package's report covers its submodules, so skip packages holding model data.
        for m in mine:
            if (
                m.public
                and not m.model_data
                and not any(d.startswith(m.name + ".") for d in data)
            ):
                root = package.src / m.name.split(".")[0]
                targets.setdefault(root, []).append((m.path, m.name))
    return targets


def _source_size(root: Path) -> int:
    """Bytes of source and stubs under a package root, which pyright's time tracks."""
    return sum(p.stat().st_size for p in root.rglob("*") if p.suffix in (".py", ".pyi"))


def _report(targets: list[_Target], stdout: str, stderr: str) -> list[Finding]:
    """Each target's findings from pyright's report on the package root holding them."""
    try:
        completeness = json.loads(stdout)["typeCompleteness"]
    except (json.JSONDecodeError, KeyError):
        completeness = None
    return [
        f
        for path, name in targets
        for f in _target_report(path, name, completeness, stderr)
    ]


def _target_report(
    path: Path, name: str, completeness: dict[str, Any] | None, stderr: str
) -> list[Finding]:
    if completeness is None:
        return [Finding(f"{name}: pyright failed: {stderr.strip()[-300:]}", path)]
    if not completeness.get("packageRootDirectory"):
        return [Finding(f"{name}: pyright did not resolve the installed package", path)]
    if not completeness.get("pyTypedPath"):
        return [
            Finding(f"{name}: no py.typed, so type checkers treat it as untyped", path)
        ]
    # pyright names each exported symbol by the public module that exports it, so a module's are those under its name.
    exported = [
        s
        for s in completeness["symbols"]
        if s["isExported"] and s["name"].startswith(f"{name}.")
    ]
    total = len(exported)
    # pyright scores an empty public surface 0, but nothing exported is nothing untyped.
    score = sum(s["isTypeKnown"] for s in exported) / total if total else 1
    if score >= 1:
        return []
    findings = [
        Finding(f"{name}: {score:.1%} of {total} exported symbols fully typed", path)
    ]
    incomplete = [s for s in exported if not s["isTypeKnown"]]
    for symbol in incomplete[:_SHOWN_PER_PACKAGE]:
        first = next(
            (
                d["message"].splitlines()[0]
                for d in symbol["diagnostics"]
                if d["severity"] == "error"
            ),
            "type not known",
        )
        findings.append(Finding(f"  {symbol['name']}: {first}", path, severity="info"))
    if len(incomplete) > _SHOWN_PER_PACKAGE:
        findings.append(
            Finding(
                f"  ... {len(incomplete) - _SHOWN_PER_PACKAGE} more",
                path,
                severity="info",
            )
        )
    return findings


if __name__ == "__main__":
    main("type completeness", check)
