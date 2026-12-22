#!/usr/bin/env python3
"""Write a codegen sync changelog fragment for every generated client.

Usage: python codegen/gen_fragments.py
  Only for a smithy-python pointer move, after `make clients`. The text comes from
  CODEGEN_SYNC_CHANGELOG.md in the repo root. A client whose smithy dependencies moved
  a major or minor since the merge-base with origin/develop gets a `feature` fragment
  (minor bump), any other client an `enhancement` (patch). Diffing against develop
  means committing the regenerated files first does not hide a move.
"""

import json
import re
import subprocess
import sys
import time
import tomllib
from pathlib import Path
from typing import Any

from gen_client import load_services

CODEGEN_DIR = Path(__file__).resolve().parent
REPO = CODEGEN_DIR.parent
CLIENTS = REPO / "clients"
POINTER = CODEGEN_DIR / "smithy-python.toml"
SYNC_CHANGELOG = REPO / "CODEGEN_SYNC_CHANGELOG.md"
DEVELOP = "origin/develop"
SMITHY_PYTHON_COMPARE = "https://github.com/smithy-lang/smithy-python/compare"
# An older file is assumed to be left over from a previous sync.
SYNC_CHANGELOG_MAX_AGE_SECONDS = 8 * 60 * 60
_SMITHY_REQUIREMENT = re.compile(
    r"^\s*(?P<name>smithy[-_][A-Za-z0-9_.-]*)\s*(?:\[[^\]]*\])?\s*"
    r"(?:~=|==|>=)\s*(?P<major>\d+)\.(?P<minor>\d+)",
    re.IGNORECASE,
)


def main() -> None:
    previous, commit = _pointer_commits()
    description = _description(previous, commit)
    base = _base_commit()
    for name in _generated_clients():
        _write_fragment(name, commit, _fragment_type(name, base), description)


def _pointer_commits() -> tuple[str, str]:
    with POINTER.open("rb") as f:
        pointer = tomllib.load(f)
    commits = []
    for key in ("previous_commit", "commit"):
        value = pointer.get(key)
        if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{40}", value):
            sys.exit(
                f"{POINTER}: {key} must be a full 40-character hash, got {value!r}"
            )
        commits.append(value)
    previous, commit = commits
    if previous == commit:
        sys.exit(f"{POINTER}: previous_commit and commit must differ")
    return previous, commit


def _description(previous: str, commit: str) -> str:
    changes = f"{SMITHY_PYTHON_COMPARE}/{previous}...{commit}"
    reminder = f"write the changelog text for this codegen sync of {changes}"
    if not SYNC_CHANGELOG.exists():
        SYNC_CHANGELOG.touch()
        sys.exit(f"created empty {SYNC_CHANGELOG}; {reminder}")
    age = time.time() - SYNC_CHANGELOG.stat().st_mtime
    if age > SYNC_CHANGELOG_MAX_AGE_SECONDS:
        sys.exit(f"{SYNC_CHANGELOG} is {age / 3600:.1f} hours old; {reminder}")
    text = SYNC_CHANGELOG.read_text().strip()
    if not text:
        sys.exit(f"{SYNC_CHANGELOG} is empty; {reminder}")
    link = f"[smithy-python {previous[:7]}..{commit[:7]}]({changes})"
    return f"Codegen sync for {link}: {text}"


def _generated_clients() -> list[str]:
    return [f"aws-sdk-{service.slug}" for service in load_services()]


def _base_commit() -> str:
    result = subprocess.run(
        ["git", "merge-base", "HEAD", DEVELOP],
        cwd=REPO,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        sys.exit(f"cannot diff client dependencies: no merge-base with {DEVELOP}")
    return result.stdout.strip()


def _fragment_type(name: str, base: str) -> str:
    before = _pyproject_at(name, base)
    # A client absent from the base has no baseline to have moved from.
    if before is None:
        return "enhancement"
    after = _read_pyproject(CLIENTS / name / "pyproject.toml")
    return (
        "feature" if _smithy_series(before) != _smithy_series(after) else "enhancement"
    )


def _pyproject_at(name: str, base: str) -> dict[str, Any] | None:
    result = subprocess.run(
        ["git", "show", f"{base}:clients/{name}/pyproject.toml"],
        cwd=REPO,
        capture_output=True,
        text=True,
    )
    return tomllib.loads(result.stdout) if result.returncode == 0 else None


def _read_pyproject(path: Path) -> dict[str, Any]:
    with path.open("rb") as f:
        return tomllib.load(f)


def _smithy_series(pyproject: dict[str, Any]) -> dict[str, tuple[int, int]]:
    """Maps each smithy dependency to the highest major.minor it requires."""
    project = pyproject.get("project", {})
    requirements = list(project.get("dependencies", []))
    for extra in project.get("optional-dependencies", {}).values():
        requirements.extend(extra)

    series: dict[str, tuple[int, int]] = {}
    for requirement in requirements:
        match = _SMITHY_REQUIREMENT.match(requirement)
        if match:
            name = match["name"].lower().replace("_", "-")
            found = (int(match["major"]), int(match["minor"]))
            series[name] = max(series.get(name, found), found)
    return series


def _write_fragment(name: str, commit: str, kind: str, description: str) -> None:
    changes = CLIENTS / name / ".changes" / "next-release"
    # Keyed by target commit: a rerun for the same pin overwrites, a later sync adds.
    fragment = changes / f"{name}-{kind}-codegen-sync-{commit}.json"
    fragment.parent.mkdir(parents=True, exist_ok=True)
    # A rerun can change the type, which would otherwise leave both files behind.
    for stale in changes.glob(f"{name}-*-codegen-sync-{commit}.json"):
        if stale != fragment:
            stale.unlink()
    entry = {"type": kind, "description": description}
    fragment.write_text(json.dumps(entry, indent=2) + "\n")
    print(f"wrote {fragment}")


if __name__ == "__main__":
    main()
