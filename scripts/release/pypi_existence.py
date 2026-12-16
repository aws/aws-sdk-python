#!/usr/bin/env python3
# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""Check that each client and package added since a base ref exists on PyPI.

A new project must exist on PyPI, owned only by the ``aws`` account, before we
ship it. Its releases must all be yanked or deleted, except a 0.0.0 placeholder.
"""

import argparse
import json
import subprocess
import sys
import tomllib
import urllib.error
import urllib.request
from collections.abc import Callable, Sequence
from pathlib import Path

OWNER = "aws"
PLACEHOLDER_VERSION = "0.0.0"
_PROJECT_GLOBS = (":(glob)clients/*/pyproject.toml", ":(glob)packages/*/pyproject.toml")
_PYPI_URL = "https://pypi.org/pypi/{name}/json"

# Returns the PyPI JSON for a project, or None when the project does not exist.
Fetch = Callable[[str], dict | None]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "base", help="Git ref to compare against, such as origin/develop."
    )
    args = parser.parse_args(argv)

    root = Path.cwd()
    names = new_project_names(root, added_pyprojects(args.base))
    if not names:
        print("No new clients or packages.")
        return 0

    problems = check_existence(names, fetch_pypi)
    for name in names:
        print(f"{name}: {problems.get(name, 'exists')}")
    if problems:
        print(
            f"\n::error::{len(problems)} new project(s) are not ready to ship. "
            f"Each needs a PyPI project owned only by '{OWNER}', with no live "
            f"release besides a {PLACEHOLDER_VERSION} placeholder."
        )
        return 1
    return 0


def added_pyprojects(base: str) -> list[str]:
    """List the client and package pyproject.toml files added since ``base``."""
    result = subprocess.run(
        [
            "git",
            "diff",
            "--name-only",
            "--no-renames",
            "--diff-filter=A",
            f"{base}...HEAD",
            "--",
            *_PROJECT_GLOBS,
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.split()


def new_project_names(root: Path, pyprojects: Sequence[str]) -> list[str]:
    """Read the distribution name from each pyproject.toml."""
    names = []
    for path in pyprojects:
        with (root / path).open("rb") as file:
            names.append(tomllib.load(file)["project"]["name"])
    return sorted(names)


def check_existence(names: Sequence[str], fetch: Fetch) -> dict[str, str]:
    """Map each name that is not ready to ship to the reason why."""
    problems = {}
    for name in names:
        problem = existence_problem(fetch(name))
        if problem:
            problems[name] = problem
    return problems


def existence_problem(project: dict | None) -> str | None:
    """Say why a PyPI project is not ready for its first release, if it isn't."""
    if project is None:
        return "missing: no project on PyPI yet"
    ownership = project.get("ownership") or {}
    owners = {
        role["user"] for role in ownership.get("roles", []) if role["role"] == "Owner"
    }
    if owners != {OWNER}:
        listed = ", ".join(sorted(owners)) or "none"
        return f"wrong owner: owned by {listed}, not only '{OWNER}'"
    released = [
        version
        for version, files in project.get("releases", {}).items()
        if version != PLACEHOLDER_VERSION and any(not f["yanked"] for f in files)
    ]
    if released:
        return f"already released: has {len(released)} release(s) besides {PLACEHOLDER_VERSION}"
    return None


def fetch_pypi(name: str) -> dict | None:
    request = urllib.request.Request(
        _PYPI_URL.format(name=name), headers={"Accept": "application/json"}
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise


if __name__ == "__main__":
    sys.exit(main())
