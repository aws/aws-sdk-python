#!/usr/bin/env python
# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""Ensures public classes, functions, methods and constants have docstrings.

Docstrings are the API reference customers read in their editor and in the
generated docs; an undocumented public symbol is a blank page there. Internal
symbols (underscore-prefixed, dunders, or anything in an underscore-prefixed
module) are exempt, since nobody outside the package reads them. Classes,
functions and methods are checked with ruff's pydocstyle rules. A method that
overrides a documented one is exempt, since editors and the generated docs show
the inherited docstring (``inspect.getdoc``) for it. Module-level
constants carry an attribute docstring (a string literal right after the
assignment), which no ruff rule checks, so that part is an AST pass.
"""

import ast
import functools
import importlib
import inspect
import re
import sys
from pathlib import Path

from _common import (
    ROOT,
    Finding,
    Module,
    Package,
    analyzed_modules,
    is_model_data,
    main,
    map_packages,
    module_findings,
    packages,
    relative,
    ruff_check,
    runtime_modules,
)

_SELECT = "D101,D102,D103,D106"
_CONSTANT = re.compile(r"^[A-Z][A-Z0-9_]*$")
_LOCATION = re.compile(
    r"^(?P<path>[^:]+):(?P<line>\d+):\d+: (?P<message>(?P<code>D\d+) .*)"
)

# Set before the inherit workers fork: ruff's findings, and per package the
# positions of those that may inherit a docstring.
_FOUND: list[Finding] = []
_PENDING: dict[str, list[int]] = {}


def check() -> list[Finding]:
    return [
        *_without_inherited(_ruff_findings()),
        *module_findings(_constant_findings, analyzed_modules()),
    ]


def _ruff_findings() -> list[Finding]:
    # Model data is filtered here rather than excluded: ruff compiles CLI excludes
    # into every package's config, and one glob set per client made it 6x slower.
    _, lines = ruff_check(
        ["--select", _SELECT, "--output-format", "concise", "--no-cache"], packages()
    )
    projects = {relative(p.dir): p for p in packages()}

    @functools.cache
    def kept(shown: str) -> Path | None:
        path = (ROOT / shown).resolve()
        package = projects.get("/".join(shown.split("/")[:2]))
        if package is not None and _is_model_data_file(package, path):
            return None
        return path

    return [
        Finding(match["message"], path, int(match["line"]))
        for line in lines
        if (match := _LOCATION.match(line)) is not None
        and (path := kept(match["path"])) is not None
    ]


def _is_model_data_file(package: Package, path: Path) -> bool:
    """Whether ruff would have skipped ``path`` as one of ``model_data_globs(package)``."""
    if package.dir.parent.name != "clients" or not path.is_relative_to(package.src):
        return False
    root = path.relative_to(package.src).parts[0]
    return (
        root in package.roots
        and path.suffix in (".py", ".pyi")
        and is_model_data(package, path)
    )


def _without_inherited(found: list[Finding]) -> list[Finding]:
    """Drops each D102 method that shows an inherited docstring.

    Each package's methods are looked up in a worker that imports only that package.
    """
    global _FOUND
    _FOUND = found
    _PENDING.clear()
    projects = {relative(p.dir): p for p in packages()}
    for i, finding in enumerate(found):
        if not finding.message.startswith("D102 ") or finding.path is None:
            continue
        package = projects.get("/".join(relative(finding.path).split("/")[:2]))
        if package is not None:
            _PENDING.setdefault(package.dist, []).append(i)
    if not _PENDING:
        return found
    for package in packages():
        if str(package.src) not in sys.path:
            sys.path.insert(0, str(package.src))
    _modules_by_path()
    targets = [p for p in packages() if p.dist in _PENDING]
    inherited = {i for kept in map_packages(_inherited, targets) for i in kept}
    return [f for i, f in enumerate(found) if i not in inherited]


def _inherited(package: Package) -> list[int]:
    return [i for i in _PENDING[package.dist] if _inherits_docstring(_FOUND[i])]


def _inherits_docstring(finding: Finding) -> bool:
    """Whether a D102 method overrides one whose docstring editors and docs show."""
    if not finding.message.startswith("D102 ") or finding.path is None:
        return False
    module = _modules_by_path().get(finding.path)
    if module is None:
        return False
    qualname = _method_qualname(module.tree, finding.line)
    if qualname is None:
        return False
    try:
        obj: object = importlib.import_module(module.name)
        for part in qualname:
            obj = getattr(obj, part)
    except Exception:  # noqa: BLE001
        return False
    return inspect.getdoc(obj) is not None


@functools.cache
def _modules_by_path() -> dict[Path, Module]:
    return {m.path.resolve(): m for m in runtime_modules()}


def _method_qualname(tree: ast.Module, line: int) -> list[str] | None:
    def walk(body: list[ast.stmt], prefix: list[str]) -> list[str] | None:
        for node in body:
            if isinstance(node, ast.ClassDef):
                if (found := walk(node.body, [*prefix, node.name])) is not None:
                    return found
            elif (
                isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                and node.lineno == line
                and prefix
            ):
                return [*prefix, node.name]
        return None

    return walk(tree.body, [])


def _constant_findings(module: Module) -> list[Finding]:
    findings: list[Finding] = []
    if not module.public:
        return findings
    body = module.tree.body
    for index, node in enumerate(body):
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
        elif isinstance(node, ast.AnnAssign):
            target = node.target
        else:
            continue
        if not isinstance(target, ast.Name) or not _CONSTANT.match(target.id):
            continue
        following = body[index + 1] if index + 1 < len(body) else None
        documented = (
            isinstance(following, ast.Expr)
            and isinstance(following.value, ast.Constant)
            and isinstance(following.value.value, str)
        )
        if not documented:
            findings.append(
                Finding(
                    f"public constant {target.id} has no docstring",
                    module.path,
                    node.lineno,
                )
            )
    return findings


if __name__ == "__main__":
    main("docstrings", check)
