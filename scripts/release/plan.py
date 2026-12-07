#!/usr/bin/env python3
# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""Plan the next release of the clients and packages from their changelog fragments."""

import argparse
import json
import re
import sys
import tomllib
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from graphlib import TopologicalSorter
from pathlib import Path

META_PACKAGE = "aws-sdk-python"
CHANGE_TYPES = (
    "api-change",
    "breaking",
    "feature",
    "enhancement",
    "bugfix",
    "dependency",
    "alignment",
)

_CLIENTS_DIR = "clients"
_PACKAGES_DIR = "packages"
# CAUTION: add 4 here at the manual GA.
_MAJORS = (0,)
_RELEASE_FILE = re.compile(r"^\d+\.\d+\.\d+\.json$")
_CONSTRAINED_DEPENDENCY = re.compile(
    r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)\s*(?:\[[^\]]*\])?\s*(~=|==)"
)
_VERSION = re.compile(r"\d+\.\d+\.\d+")
_VERSION_ASSIGNMENT = re.compile(
    r"""^__version__\s*=\s*["']([^"']+)["']""", re.MULTILINE
)


class InvalidState(Exception):
    """The repository cannot release in its current state."""

    def __init__(self, problems: Sequence[str]):
        super().__init__("\n".join(problems))
        self.problems = list(problems)


@dataclass
class PackageVersionPlan:
    """Version plan for a single package."""

    name: str
    current_version: str | None
    new_version: str
    change_type: str
    path: str
    changelog_note: str | None = None


@dataclass
class VersionPlan:
    """Complete version plan for the packages of one repository."""

    packages: list[PackageVersionPlan]

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2)


@dataclass
class Release:
    """A version plan with the reasons that the table shows."""

    plan: VersionPlan
    reasons: dict[str, str]
    lockstep: str | None


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Show what the next release contains.")
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[2]
    )
    parser.add_argument(
        "--json", metavar="PATH", help="Write the plan as JSON; '-' for stdout."
    )
    parser.add_argument(
        "--next-minor",
        action="store_true",
        help="Print the J.N minor that the next lockstep release moves the clients to.",
    )
    args = parser.parse_args(argv)

    try:
        if args.next_minor:
            print(".".join(next_lockstep_version(args.root).split(".")[:2]))
            return 0
        release = plan_release(args.root)
    except InvalidState as error:
        print("The repository is not in a releasable state:", file=sys.stderr)
        for problem in error.problems:
            print(f"  {problem}", file=sys.stderr)
        return 1

    if args.json == "-":
        print(release.plan.to_json())
        return 0
    if args.json:
        Path(args.json).write_text(release.plan.to_json() + "\n")
    print(format_table(release))
    return 0


def plan_release(root: Path) -> Release:
    """Plan the release of every client and package under root."""
    packages = _load_packages(root)
    problems = [
        problem for package in packages.values() for problem in package.problems
    ]
    problems += [
        f"{name} pins in-repo dependency {dependency} with ==; use ~="
        for name, package in packages.items()
        for dependency, operator in package.constrained.items()
        if operator == "==" and dependency in packages
    ]
    problems += [
        f"{name} is at {package.version}; clients and the meta-package must be 0.x"
        for name, package in packages.items()
        if package.in_lockstep_scope and _parse(package.version)[0] not in _MAJORS
    ]
    if problems:
        raise InvalidState(problems)

    plans: dict[str, _Plan] = {}
    initial = {
        name for name, p in packages.items() if p.is_unreleased_client and p.fragments
    }
    order = _release_order(packages)
    _plan_own_and_propagated(packages, order, plans, initial, frozen=set())

    lockstep_version = None
    if any(
        name in plans and plans[name].bump == "minor"
        for name in _lockstep_names(packages)
    ):
        lockstep_version = next_lockstep_version(root, packages)
        frozen = _apply_lockstep(packages, plans, lockstep_version)
        _plan_own_and_propagated(packages, order, plans, initial, frozen=frozen)

    _plan_initial_releases(packages, plans, initial, lockstep_version)

    entries: list[PackageVersionPlan] = []
    reasons: dict[str, str] = {}
    for name, package in packages.items():
        plan = plans.get(name)
        if plan is None:
            continue
        entries.append(
            PackageVersionPlan(
                name=name,
                current_version=None if name in initial else package.version,
                new_version=plan.new_version,
                change_type=plan.bump if plan.bump != "initial" else "minor",
                path=str(package.path),
            )
        )
        reasons[name] = plan.reason
    return Release(VersionPlan(entries), reasons, lockstep_version)


def next_lockstep_version(
    root: Path, packages: "dict[str, _Package] | None" = None
) -> str:
    """Return the J.(N+1).0 that a lockstep release moves every client to."""
    packages = packages if packages is not None else _load_packages(root)
    major, minor = _prevailing_series(packages)
    return f"{major}.{minor + 1}.0"


def format_table(release: Release) -> str:
    """Render the plan as a table with the reason for each version."""
    rows = [("package", "current", "new", "bump", "why")]
    for entry in release.plan.packages:
        bump = "initial" if entry.current_version is None else entry.change_type
        rows.append(
            (
                entry.name,
                entry.current_version or "unreleased",
                entry.new_version,
                bump,
                release.reasons[entry.name],
            )
        )
    widths = [max(len(row[i]) for row in rows) for i in range(4)]
    lines = [
        "  ".join(cell.ljust(widths[i]) for i, cell in enumerate(row[:4]))
        + f"  {row[4]}"
        for row in rows
    ]
    header = (
        f"Lockstep release: clients and {META_PACKAGE} move to {release.lockstep}"
        if release.lockstep
        else "No lockstep release."
    )
    lines = [header, "", *lines]
    if len(rows) == 1:
        lines.append("(nothing to release)")
    return "\n".join(lines)


@dataclass
class _Plan:
    new_version: str
    bump: str
    reason: str


@dataclass
class _Package:
    name: str
    path: Path
    kind: str
    version: str
    released: bool
    fragments: list[str]
    constrained: dict[str, str]
    problems: list[str]

    @property
    def is_unreleased_client(self) -> bool:
        return self.kind == "client" and not self.released

    @property
    def in_lockstep_scope(self) -> bool:
        return self.kind in ("client", "meta")


def _load_packages(root: Path) -> dict[str, _Package]:
    packages: dict[str, _Package] = {}
    for directory in (_CLIENTS_DIR, _PACKAGES_DIR):
        for path in sorted((root / directory).glob("*/pyproject.toml")):
            package = _load_package(path.parent, directory)
            packages[package.name] = package

    names = set(packages)
    for package in packages.values():
        package.constrained = {
            dep: op
            for dep, op in package.constrained.items()
            if dep in names and dep != package.name
        }
    return packages


def _load_package(path: Path, directory: str) -> _Package:
    with open(path / "pyproject.toml", "rb") as f:
        pyproject = tomllib.load(f)
    project = pyproject["project"]
    name = _normalize(project["name"])
    kind = (
        "package"
        if directory == _PACKAGES_DIR
        else "meta"
        if name == META_PACKAGE
        else "client"
    )

    problems: list[str] = []
    fragments = _load_fragments(path, name, problems)
    changes = path / ".changes"
    released = changes.is_dir() and any(
        _RELEASE_FILE.match(f.name) for f in changes.iterdir()
    )

    try:
        version = _read_version(path, pyproject)
    except ValueError as error:
        problems.append(str(error))
        # A recorded problem fails the plan before this version is used.
        version = "0.0.0"

    return _Package(
        name=name,
        path=path,
        kind=kind,
        version=version,
        released=released,
        fragments=fragments,
        constrained=_constrained_dependencies(project),
        problems=problems,
    )


def _load_fragments(path: Path, name: str, problems: list[str]) -> list[str]:
    directory = path / ".changes" / "next-release"
    types: list[str] = []
    if not directory.is_dir():
        return types
    for fragment in sorted(directory.glob("*.json")):
        if fragment.name == "SUMMARY.json":
            continue
        try:
            change_type = json.loads(fragment.read_text()).get("type")
        except (OSError, json.JSONDecodeError, AttributeError) as error:
            problems.append(f"{name}: cannot read fragment {fragment.name}: {error}")
            continue
        if change_type not in CHANGE_TYPES:
            problems.append(
                f"{name}: fragment {fragment.name} has unknown type {change_type!r}"
            )
            continue
        types.append(change_type)
    return types


def _read_version(path: Path, pyproject: dict) -> str:
    project = pyproject["project"]
    if "version" in project:
        return _check_version(path, project["version"])
    relative = pyproject.get("tool", {}).get("hatch", {}).get("version", {}).get("path")
    if relative is None:
        raise ValueError(
            f"{path.name}: no version in pyproject.toml and no hatch version path"
        )
    match = _VERSION_ASSIGNMENT.search((path / relative).read_text())
    if match is None:
        raise ValueError(f"{path.name}: no __version__ in {relative}")
    return _check_version(path, match.group(1))


def _check_version(path: Path, version: str) -> str:
    if not _VERSION.fullmatch(version):
        raise ValueError(f"{path.name}: version {version!r} is not major.minor.patch")
    return version


def _constrained_dependencies(project: dict) -> dict[str, str]:
    requirements = list(project.get("dependencies", []))
    for group in project.get("optional-dependencies", {}).values():
        requirements.extend(group)
    constrained: dict[str, str] = {}
    for requirement in requirements:
        match = _CONSTRAINED_DEPENDENCY.match(requirement)
        if match:
            constrained[_normalize(match.group(1))] = match.group(2)
    return constrained


def _normalize(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _release_order(packages: dict[str, _Package]) -> list[str]:
    graph = {name: set(package.constrained) for name, package in packages.items()}
    return list(TopologicalSorter(graph).static_order())


def _lockstep_names(packages: dict[str, _Package]) -> list[str]:
    return [name for name, package in packages.items() if package.in_lockstep_scope]


def _prevailing_series(packages: dict[str, _Package]) -> tuple[int, int]:
    released = [
        _parse(package.version)
        for package in packages.values()
        if package.kind == "client" and package.released
    ]
    if not released:
        raise InvalidState(["no released client to take the prevailing version from"])
    major = max(version[0] for version in released)
    return major, max(version[1] for version in released if version[0] == major)


def _plan_own_and_propagated(
    packages: dict[str, _Package],
    order: list[str],
    plans: dict[str, _Plan],
    initial: set[str],
    frozen: set[str],
) -> None:
    for name in order:
        package = packages[name]
        if name in frozen or name in initial:
            continue
        bump, reason = _own_bump(package)
        for dependency, operator in sorted(package.constrained.items()):
            moved = plans.get(dependency)
            if moved is not None and moved.bump in ("minor", "major"):
                if bump not in ("minor", "major"):
                    bump, reason = (
                        "minor",
                        f"`{operator}` range on {dependency} moves to {moved.new_version}",
                    )
                break
        if bump == "none":
            plans.pop(name, None)
        else:
            plans[name] = _Plan(_apply_bump(package.version, bump), bump, reason)


def _own_bump(package: _Package) -> tuple[str, str]:
    types = set(package.fragments)
    if not types:
        return "none", ""
    reason = ", ".join(sorted(types))
    if package.in_lockstep_scope:
        minor = "breaking" in types or (
            "feature" in types and (package.released or package.kind == "meta")
        )
        return ("minor" if minor else "patch"), reason
    if "breaking" in types:
        return ("major" if _parse(package.version)[0] >= 1 else "minor"), reason
    if "feature" in types:
        return "minor", reason
    return "patch", reason


def _apply_lockstep(
    packages: dict[str, _Package], plans: dict[str, _Plan], target: str
) -> set[str]:
    missing = [
        name
        for name, package in packages.items()
        if package.in_lockstep_scope
        and package.kind != "meta"
        and not package.fragments
    ]
    if missing:
        raise InvalidState(
            [
                f"lockstep release {target} needs a fragment in .changes/next-release for:"
            ]
            + [f"  {name}" for name in missing]
        )

    frozen: set[str] = set()
    problems: list[str] = []
    for name, package in packages.items():
        if not package.in_lockstep_scope or package.is_unreleased_client:
            continue
        if _parse(target) <= _parse(package.version):
            problems.append(
                f"{name} is at {package.version}, not below lockstep version {target}"
            )
            continue
        own = plans.get(name)
        reason = (
            "lockstep"
            if own is None or own.bump != "minor"
            else f"{own.reason}; lockstep"
        )
        plans[name] = _Plan(target, "minor", reason)
        frozen.add(name)
    if problems:
        raise InvalidState(problems)
    return frozen


def _plan_initial_releases(
    packages: dict[str, _Package],
    plans: dict[str, _Plan],
    initial: set[str],
    lockstep_version: str | None,
) -> None:
    if not initial:
        return
    if lockstep_version is None:
        major, minor = _prevailing_series(packages)
        version = f"{major}.{minor}.0"
    else:
        version = lockstep_version
    for name in initial:
        plans[name] = _Plan(version, "initial", "initial client release")


def _apply_bump(version: str, bump: str) -> str:
    major, minor, patch = _parse(version)
    if bump == "major":
        return f"{major + 1}.0.0"
    if bump == "minor":
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"


def _parse(version: str) -> tuple[int, int, int]:
    major, minor, patch = (int(part) for part in version.split("."))
    return major, minor, patch


if __name__ == "__main__":
    sys.exit(main())
