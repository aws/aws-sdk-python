#!/usr/bin/env python
# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""Lints and type-checks each client and package against only its own dependencies.

Each project resolves its own locked dependencies, so a missing one fails here
even when a sibling has it. Projects with identical dependencies and pyright
settings share one pyright run, each as its own execution environment, so they
still can't import each other. Output is printed per project, in project order.

Usage: project_checks.py RUFF_VERSION PYRIGHT_VERSION PYTHON_VERSION PROJECT...
"""

import functools
import hashlib
import json
import os
import subprocess
import sys
import tomllib
from collections import defaultdict
from collections.abc import Callable
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
# The Makefile's SMITHY_RUNTIME `--with` options, applied to every pyright run.
RUNTIME_WITH = os.environ.get("SMITHY_RUNTIME_WITH", "").split()
# One venv per distinct set of resolved dependencies, shared by its batches.
ENVS = ROOT / ".venv-project-checks"
# Source the concurrent runs split, as a run takes ~0.1 GB per MB it checks.
IN_FLIGHT_BYTES = 64_000_000
# Node's default ~4 GB heap runs out near 100 average clients.
MAX_BATCH_BYTES = 16_000_000
# Pyright settings a batch can't give each of its projects separately.
UNBATCHABLE = {
    "executionEnvironments",
    "extends",
    "stubPath",
    "typeshedPath",
    "typingsPath",
    "venv",
    "venvPath",
}
# Path lists, relative to the project, that a batch repeats for each project.
PER_PROJECT_PATHS = ("exclude", "ignore", "strict")

type Result = tuple[bool, str]


@dataclass(frozen=True)
class Batch:
    """Projects type-checked by one pyright run."""

    projects: list[str]
    settings: dict[str, Any]
    env: Path


def main() -> int:
    ruff, pyright, python, *projects = sys.argv[1:]
    workers = os.cpu_count() or 4
    with ThreadPoolExecutor(max_workers=workers) as pool:
        keys = dict(zip(projects, pool.map(_batch_key, projects), strict=True))
        batches = _batches(
            projects, keys, min(MAX_BATCH_BYTES, IN_FLIGHT_BYTES // workers)
        )
        # Each venv is synced once, from any one of the projects that resolve it.
        envs = {batch.env: batch.projects[0] for batch in batches}
        synced = dict(
            zip(envs, pool.map(_sync, envs, envs.values(), [python] * len(envs)))
        )
        batched = {p for batch in batches for p in batch.projects}
        jobs: list[tuple[list[str], Callable[[], dict[str, Result]]]] = [
            (
                batch.projects,
                functools.partial(_pyright_batch, batch, synced[batch.env], pyright),
            )
            for batch in batches
        ]
        jobs += [
            ([p], functools.partial(_pyright_alone, p, python, pyright))
            for p in projects
            if p not in batched
        ]
        # Starting the biggest first keeps one from running alone at the end.
        jobs.sort(key=lambda job: sum(map(_source_bytes, job[0])), reverse=True)
        type_checks: dict[str, Future[dict[str, Result]]] = {}
        for members, job in jobs:
            type_checks.update(dict.fromkeys(members, pool.submit(job)))
        lints = {p: pool.submit(_lint, p, ruff) for p in projects}

        failed: list[str] = []
        for project in projects:
            lint_ok, lint_output = lints[project].result()
            type_ok, type_output = type_checks[project].result()[project]
            if lint_ok and type_ok:
                print(f"ok   {project}", flush=True)
            else:
                failed.append(project)
                print(f"FAIL {project}\n{lint_output}{type_output}", flush=True)
    if failed:
        print(
            f"\n{len(failed)} of {len(projects)} project(s) failed: {' '.join(failed)}"
        )
        return 1
    print(f"\n{len(projects)} project(s) passed.")
    return 0


@functools.cache
def _source_bytes(project: str) -> int:
    """Returns the size of the project's Python sources, which predicts its run time."""
    return sum(
        f.stat().st_size
        for d in ("src", "tests")
        for pattern in ("*.py", "*.pyi")
        for f in (ROOT / project / d).rglob(pattern)
    )


def _dirs(project: str) -> list[str]:
    return [d for d in (f"{project}/src", f"{project}/tests") if (ROOT / d).is_dir()]


def _group(project: str) -> list[str]:
    pyproject = ROOT / project / "pyproject.toml"
    return ["--group", "test"] if "\ntest = [" in pyproject.read_text() else []


def _run(commands: list[list[str]], **env: str) -> Result:
    """Runs every command and returns whether all passed, with the failures' output."""
    output: list[str] = []
    for command in commands:
        proc = subprocess.run(
            command,
            cwd=ROOT,
            env=os.environ | env,
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            shown = " ".join([*(f"{k}={v}" for k, v in env.items()), *command])
            output.append(f"$ {shown}\n{proc.stdout}{proc.stderr}")
    return not output, "".join(output)


def _lint(project: str, ruff: str) -> Result:
    # Both commands run, so one failing project reports lint and format errors together.
    pyproject = str(ROOT / project / "pyproject.toml")
    dirs = _dirs(project)
    return _run(
        [
            ["uvx", f"ruff@{ruff}", "check", "--config", pyproject, *dirs],
            ["uvx", f"ruff@{ruff}", "format", "--check", "--config", pyproject, *dirs],
        ]
    )


def _batch_key(project: str) -> tuple[str, str] | None:
    """The resolved dependencies and pyright settings a batch must share, or None to run alone."""
    pyproject = tomllib.loads((ROOT / project / "pyproject.toml").read_text())
    settings = pyproject.get("tool", {}).get("pyright")
    if settings is None or not _batchable(project, settings):
        return None
    command = ["uv", "export", "--quiet", "--project", project, *_group(project)]
    command += ["--no-emit-project", "--no-hashes", "--no-header", "--no-annotate"]
    proc = subprocess.run(
        command, cwd=ROOT, capture_output=True, text=True, check=False
    )
    if proc.returncode != 0:
        return None  # Its own run reports why.
    # Editable path dependencies are given relative to the project.
    deps = [
        f"-e {os.path.normpath(ROOT / project / line[3:])}"
        if line.startswith("-e ")
        else line
        for line in proc.stdout.splitlines()
    ]
    return "\n".join(deps), json.dumps(settings, sort_keys=True)


def _batchable(project: str, settings: dict[str, Any]) -> bool:
    """Returns whether a batch can give the project the settings its own run has."""
    root = ROOT / project
    return (
        # Without an explicit exclude, pyright also skips any venv it finds.
        "exclude" in settings
        and not UNBATCHABLE & settings.keys()
        and bool(_dirs(project))
        # Pyright reads these from the project root.
        and not (root / "pyrightconfig.json").exists()
        and not (root / "typings").exists()
        # Pyright follows .pth files in a project's extraPaths, but not in an
        # execution environment's.
        and not any(p for d in _extra_paths(project, settings) for p in d.glob("*.pth"))
    )


def _extra_paths(project: str, settings: dict[str, Any]) -> list[Path]:
    """Returns the import paths pyright adds when the project runs alone."""
    root = ROOT / project
    paths = [root / path for path in settings.get("extraPaths", [])]
    # autoSearchPaths puts src first, unless src is a package itself.
    src = root / "src"
    if (
        settings.get("autoSearchPaths", True)
        and src.is_dir()
        and not (src / "__init__.py").exists()
    ):
        paths.insert(0, src)
    return paths


def _batches(
    projects: list[str], keys: dict[str, tuple[str, str] | None], max_bytes: int
) -> list[Batch]:
    """Splits projects that share a key with others into batches of up to max_bytes."""
    groups: dict[tuple[str, str], list[str]] = defaultdict(list)
    for project in projects:
        if (key := keys[project]) is not None:
            groups[key].append(project)
    batches: list[Batch] = []
    for (deps, settings), members in groups.items():
        if len(members) < 2:
            continue
        env = ENVS / hashlib.sha256(deps.encode()).hexdigest()[:16]
        batch: list[str] = []
        # Biggest first, so the biggest projects get batches of their own.
        for project in sorted(members, key=_source_bytes, reverse=True):
            size = sum(map(_source_bytes, batch)) + _source_bytes(project)
            if batch and size > max_bytes:
                batches.append(Batch(batch, json.loads(settings), env))
                batch = []
            batch.append(project)
        batches.append(Batch(batch, json.loads(settings), env))
    return batches


def _sync(env: Path, project: str, python: str) -> Result:
    """Installs the project's locked dependencies, without the project, into env."""
    command = ["uv", "sync", "--python", python, "--project", project]
    command += [*_group(project), "--no-install-project"]
    return _run([command], UV_PROJECT_ENVIRONMENT=str(env))


def _pyright_alone(project: str, python: str, pyright: str) -> dict[str, Result]:
    command = ["uv", "run", "--python", python, "--project", project, *_group(project)]
    command += [*RUNTIME_WITH, "--with", f"pyright=={pyright}", "pyright"]
    command += ["-p", project]
    return {project: _run([command + _dirs(project)])}


def _pyright_batch(batch: Batch, synced: Result, pyright: str) -> dict[str, Result]:
    """Runs pyright once over the batch and splits its findings by project."""
    if not synced[0]:
        return dict.fromkeys(batch.projects, synced)
    config = batch.env / f"{Path(batch.projects[0]).name}.json"
    config.write_text(json.dumps(_batch_config(batch, config.parent), indent=2))
    python_path = str(batch.env / "bin" / "python")
    command = ["uv", "run", "--no-project", "--python", python_path, *RUNTIME_WITH]
    command += ["--with", f"pyright=={pyright}", "pyright"]
    command += ["--outputjson", "-p", str(config)]
    proc = subprocess.run(
        command, cwd=ROOT, capture_output=True, text=True, check=False
    )
    shown = f"$ {' '.join(command)}\n"
    try:
        report = json.loads(proc.stdout) if proc.returncode in (0, 1) else None
    except json.JSONDecodeError:
        report = None
    if report is None:
        # Pyright did not finish, so no project in the batch passes.
        return dict.fromkeys(batch.projects, (False, shown + proc.stdout + proc.stderr))
    diagnostics: dict[str, list[dict[str, Any]]] = {p: [] for p in batch.projects}
    for diagnostic in report["generalDiagnostics"]:
        file = Path(diagnostic["file"])
        owners = [p for p in batch.projects if file.is_relative_to(ROOT / p)]
        # Pyright checks only files in the projects; anything else fails them all.
        for project in owners or batch.projects:
            diagnostics[project].append(diagnostic)
    results: dict[str, Result] = {}
    for project, found in diagnostics.items():
        errors, text = _pyright_text(found)
        results[project] = (
            (True, "") if not errors else (False, shown + text + proc.stderr)
        )
    return results


def _batch_config(batch: Batch, root: Path) -> dict[str, Any]:
    """Returns a pyright config, kept in root, with an environment for each project."""

    def rel(path: Path) -> str:
        # Pyright ignores absolute include, exclude, ignore and strict paths.
        return os.path.relpath(path, root)

    config = {
        k: v
        for k, v in batch.settings.items()
        if k not in ("include", "extraPaths", *PER_PROJECT_PATHS)
    }
    # A project's own run passes its src and tests dirs, which replace include.
    config["include"] = [rel(ROOT / d) for p in batch.projects for d in _dirs(p)]
    for key in PER_PROJECT_PATHS:
        if key in batch.settings:
            config[key] = [
                rel(ROOT / p / path)
                for p in batch.projects
                for path in batch.settings[key]
            ]
    environments = [
        {
            "root": rel(ROOT / p),
            "extraPaths": [rel(d) for d in _extra_paths(p, batch.settings)],
        }
        for p in batch.projects
    ]
    # Files outside every project, such as dependencies and the repo's shared test
    # helpers, resolve imports with the paths that every project has.
    config["extraPaths"] = [
        path
        for path in environments[0]["extraPaths"]
        if all(path in env["extraPaths"] for env in environments)
    ]
    config["executionEnvironments"] = environments
    return config


def _pyright_text(diagnostics: list[dict[str, Any]]) -> tuple[int, str]:
    """Formats JSON diagnostics as pyright's text output does, with the error count."""
    lines: list[str] = []
    counts = dict.fromkeys(("error", "warning", "information"), 0)
    file = None
    for diagnostic in diagnostics:
        if diagnostic["file"] != file:
            file = diagnostic["file"]
            lines.append(file)
        start = diagnostic.get("range", {}).get("start")
        where = f"{start['line'] + 1}:{start['character'] + 1} - " if start else " "
        message = diagnostic["message"].replace("\n", "\n  ")
        rule = f" ({diagnostic['rule']})" if "rule" in diagnostic else ""
        lines.append(f"  {file}:{where}{diagnostic['severity']}: {message}{rule}")
        counts[diagnostic["severity"]] += 1
    lines.append(
        ", ".join(f"{n} {k if n == 1 else k + 's'}" for k, n in counts.items())
    )
    return counts["error"], "\n".join(lines) + "\n"


if __name__ == "__main__":
    sys.exit(main())
