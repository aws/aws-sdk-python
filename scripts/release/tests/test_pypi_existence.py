# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""Tests for the PyPI existence check."""

from pathlib import Path

import pytest

from scripts.release.pypi_existence import (
    check_existence,
    existence_problem,
    new_project_names,
)


def project(
    owners: tuple[str, ...] = ("aws",), releases: dict[str, list[bool]] | None = None
) -> dict:
    releases = {"0.0.0": [False]} if releases is None else releases
    return {
        "ownership": {
            "organization": None,
            "roles": [{"role": "Owner", "user": user} for user in owners],
        },
        "releases": {
            version: [{"yanked": yanked} for yanked in files]
            for version, files in releases.items()
        },
    }


@pytest.mark.parametrize(
    "data",
    [
        project(),
        project(releases={}),
        project(releases={"0.0.0": [False], "0.3.0": [True, True]}),
    ],
    ids=["placeholder", "no-releases", "yanked-only"],
)
def test_existing_projects_pass(data: dict) -> None:
    assert existence_problem(data) is None


def test_missing_project_fails() -> None:
    assert existence_problem(None) == "missing: no project on PyPI yet"


@pytest.mark.parametrize(
    ("owners", "listed"),
    [(("squatter",), "squatter"), (("aws", "squatter"), "aws, squatter"), ((), "none")],
)
def test_other_owners_fail(owners: tuple[str, ...], listed: str) -> None:
    assert existence_problem(project(owners=owners)) == (
        f"wrong owner: owned by {listed}, not only 'aws'"
    )


def test_maintainers_are_not_owners() -> None:
    data = project()
    data["ownership"]["roles"].append({"role": "Maintainer", "user": "someone"})
    assert existence_problem(data) is None


def test_real_release_fails() -> None:
    data = project(releases={"0.0.0": [False], "0.1.0": [True, False]})
    assert existence_problem(data) == "already released: has 1 release(s) besides 0.0.0"


def test_check_existence_reports_only_problems() -> None:
    pypi = {"aws_sdk_ok": project(), "aws_sdk_taken": project(owners=("x",))}
    problems = check_existence(["aws_sdk_ok", "aws_sdk_taken", "aws_sdk_new"], pypi.get)
    assert set(problems) == {"aws_sdk_taken", "aws_sdk_new"}


def test_new_project_names_reads_pyproject(tmp_path: Path) -> None:
    for directory, name in [("clients/aws-sdk-b", "aws_sdk_b"), ("packages/a", "a")]:
        (tmp_path / directory).mkdir(parents=True)
        (tmp_path / directory / "pyproject.toml").write_text(
            f'[project]\nname = "{name}"\n'
        )
    paths = ["clients/aws-sdk-b/pyproject.toml", "packages/a/pyproject.toml"]
    assert new_project_names(tmp_path, paths) == ["a", "aws_sdk_b"]
