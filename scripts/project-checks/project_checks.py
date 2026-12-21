#!/usr/bin/env python
# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""Lints and type-checks each client and package against only its own dependencies.

Each project resolves its own venv, so a missing dependency surfaces here even
when a sibling would have supplied it in a shared venv. Projects run in
parallel, but each one's output is printed whole and in project order.

Ruff lints every project in one run, since it reads each file's settings from
the nearest pyproject.toml, the same file ``--config`` names per project. A
project that run flags is rerun alone, so its output reads the same as before.

Usage: project_checks.py RUFF_VERSION PYRIGHT_VERSION PYTHON_VERSION PROJECT...
"""

import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_SOURCE = (".py", ".pyi")


def main() -> int:
    ruff, pyright, python, *projects = sys.argv[1:]
    flagged = _flagged(ruff, projects)
    failed: list[str] = []
    with ThreadPoolExecutor(max_workers=_jobs()) as pool:
        # Largest first, so the slowest projects don't start last.
        futures = {
            p: pool.submit(_check, p, p in flagged, ruff, pyright, python)
            for p in sorted(projects, key=_size, reverse=True)
        }
        for project in projects:
            ok, output = futures[project].result()
            if ok:
                print(f"ok   {project}", flush=True)
            else:
                failed.append(project)
                print(f"FAIL {project}\n{output}", flush=True)
    if failed:
        print(
            f"\n{len(failed)} of {len(projects)} project(s) failed: {' '.join(failed)}"
        )
        return 1
    print(f"\n{len(projects)} project(s) passed.")
    return 0


def _check(
    project: str, flagged: bool, ruff: str, pyright: str, python: str
) -> tuple[bool, str]:
    dirs = _dirs(project)
    pyproject = ROOT / project / "pyproject.toml"
    group = ["--group", "test"] if "\ntest = [" in pyproject.read_text() else []
    lint = [
        ["uvx", f"ruff@{ruff}", "check", "--config", str(pyproject), *dirs],
        ["uvx", f"ruff@{ruff}", "format", "--check", "--config", str(pyproject), *dirs],
    ]
    type_check = [
        "uv",
        "run",
        "--python",
        python,
        "--project",
        project,
        *group,
        "--with",
        f"pyright=={pyright}",
        "pyright",
        "-p",
        project,
        *dirs,
    ]
    # The ruff run over every project already passed this one, unless it flagged it.
    commands = [*lint, type_check] if flagged else [type_check]
    output: list[str] = []
    ok = True
    # Every command runs, so one failing project reports lint and type errors together.
    for command in commands:
        proc = _run(command)
        if proc.returncode != 0:
            ok = False
            output.append(f"$ {' '.join(command)}\n{proc.stdout}{proc.stderr}")
    return ok, "".join(output)


def _flagged(ruff: str, projects: list[str]) -> set[str]:
    """The projects that one ruff check and one ruff format --check over all flag."""
    dirs = [d for p in projects for d in _dirs(p)]
    flagged: set[str] = set()
    check = _run(["uvx", f"ruff@{ruff}", "check", "--output-format", "json", *dirs])
    if check.returncode != 0:
        try:
            files = [d["filename"] for d in json.loads(check.stdout)]
        except json.JSONDecodeError:
            files = []
        flagged |= _owners(files, projects)
    fmt = _run(["uvx", f"ruff@{ruff}", "format", "--check", *dirs])
    if fmt.returncode != 0:
        prefix = "Would reformat: "
        files = [
            line.removeprefix(prefix)
            for line in fmt.stdout.splitlines()
            if line.startswith(prefix)
        ]
        flagged |= _owners(files, projects)
    return flagged


def _owners(files: list[str], projects: list[str]) -> set[str]:
    """The projects holding ``files``, or every project if any file is in none."""
    # Every project is a clients/<name> or packages/<name> directory.
    owners = {
        "/".join(Path(os.path.relpath((ROOT / f).resolve(), ROOT)).parts[:2])
        for f in files
    }
    return owners if files and owners <= set(projects) else set(projects)


def _dirs(project: str) -> list[str]:
    return [d for d in (f"{project}/src", f"{project}/tests") if (ROOT / d).is_dir()]


def _size(project: str) -> int:
    return sum(
        f.stat().st_size
        for d in _dirs(project)
        for f in (ROOT / d).rglob("*")
        if f.suffix in _SOURCE
    )


def _jobs() -> int:
    """``VERIFY_JOBS``, else the CPUs this process may use, as in verifications' jobs()."""
    if value := os.environ.get("VERIFY_JOBS"):
        return max(1, int(value))
    try:
        return len(os.sched_getaffinity(0))
    except AttributeError:
        return os.cpu_count() or 4


def _run(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command, cwd=ROOT, capture_output=True, text=True, check=False
    )


if __name__ == "__main__":
    sys.exit(main())
