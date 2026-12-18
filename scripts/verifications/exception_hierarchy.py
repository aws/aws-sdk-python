#!/usr/bin/env python
# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""Ensures our exceptions share a root and shipped code doesn't raise generic ones.

Customers handle runtime failures (service, transport, config, credentials) by
exception type, and need one ``except`` clause that catches every error the SDK
raises on purpose. That only works if every exception class we define derives
from the package's base error. ``Exception``, ``BaseException`` and
``RuntimeError`` give a caller nothing specific to catch, so raising them is
banned. Other builtins stay allowed: ``ValueError`` or ``TypeError`` for a bad
argument signals a bug in the caller, which nobody should catch, and protocol
methods must raise ``AttributeError``, ``KeyError`` and the like.

Test helpers (``testing`` modules) are exempt from the base-class rule, since
customers never handle their errors. Raise sites are checked statically, so a
generic exception raised and caught internally is still reported.
"""

import ast
import importlib
import inspect
import sys

from _common import (
    Finding,
    Module,
    Package,
    analyzed_modules,
    load_index,
    main,
    map_packages,
    members,
    module_findings,
    packages,
    runtime_modules,
)

_BASE = "smithy_core.exceptions.SmithyError"
_GENERIC = frozenset({"Exception", "BaseException", "RuntimeError"})


def check() -> list[Finding]:
    for package in packages():
        sys.path.insert(0, str(package.src))
    # Loaded before the workers fork, so they read each module's bindings from it.
    load_index()
    return [
        # A worker imports one package's modules at a time.
        *(
            f
            for found in map_packages(_package_class_findings, packages())
            for f in found
        ),
        *module_findings(_raise_findings, analyzed_modules()),
    ]


def _package_class_findings(package: Package) -> list[Finding]:
    return [
        f
        for module in runtime_modules()
        if module.package is package
        for f in _class_findings(module)
    ]


def _class_findings(module: Module) -> list[Finding]:
    if "testing" in module.name.split("."):
        return []
    base = _resolve(_BASE)
    try:
        loaded = importlib.import_module(module.name)
    except Exception as e:
        return [
            Finding(
                f"cannot import {module.name}: {e}", module.path, severity="warning"
            )
        ]
    return [
        Finding(f"{name} does not derive from {base.__qualname__}", module.path)
        for name, obj in members(module, loaded)
        if inspect.isclass(obj)
        and issubclass(obj, BaseException)
        and not issubclass(obj, Warning)
        and obj.__module__ == module.name
        and not issubclass(obj, base)
    ]


def _raise_findings(module: Module) -> list[Finding]:
    findings: list[Finding] = []
    shadowed = set(module.defined) | set(module.imported)
    for node in ast.walk(module.tree):
        if not isinstance(node, ast.Raise) or node.exc is None:
            continue
        exc = node.exc.func if isinstance(node.exc, ast.Call) else node.exc
        if isinstance(exc, ast.Name) and exc.id in _GENERIC and exc.id not in shadowed:
            findings.append(
                Finding(f"raises generic {exc.id}", module.path, node.lineno)
            )
    return findings


def _resolve(dotted: str) -> type:
    module, _, name = dotted.rpartition(".")
    return getattr(importlib.import_module(module), name)


if __name__ == "__main__":
    main("exception hierarchy", check)
