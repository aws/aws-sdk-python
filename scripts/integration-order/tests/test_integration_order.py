"""Checks the order in which `make test-integration` runs the client projects.

Every check runs make with -n, so the order script runs but no integration test
does, and no check calls AWS.
"""

import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPT = REPO_ROOT / "scripts" / "integration-order" / "integration_order.py"
SKIPPED = "clients/aws-sdk-qbusiness"
BUILD_IDS = [
    "example-project:0b6f8a52-3c1e-4d7a-9f20-6e5d4c3b2a19",
    "example-project:7c41e9d0-58ab-4f36-b2c7-1d9e0f8a6b35",
]


def todays_order() -> list[str]:
    """Return the projects in the order of the Makefile's wildcards."""
    projects = [
        str(p.parent.relative_to(REPO_ROOT))
        for pattern in ("clients/*/pyproject.toml", "packages/*/pyproject.toml")
        for p in sorted(REPO_ROOT.glob(pattern), key=str)
    ]
    return [
        p
        for p in projects
        if (REPO_ROOT / p / "tests" / "integration").is_dir() and p != SKIPPED
    ]


def env_with(build_id: str | None) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if k != "CODEBUILD_BUILD_ID"}
    if build_id is not None:
        env["CODEBUILD_BUILD_ID"] = build_id
    return env


def dry_run(
    build_id: str | None, *args: str, cwd: Path = REPO_ROOT
) -> subprocess.CompletedProcess[str]:
    """Run `make -n test-integration`, which prints each project's test command."""
    return subprocess.run(
        ["make", "--no-print-directory", "-n", "test-integration", *args],
        cwd=cwd,
        env=env_with(build_id),
        capture_output=True,
        text=True,
        check=False,
    )


def make_order(build_id: str | None, *args: str) -> list[str]:
    proc = dry_run(build_id, *args)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    return re.findall(r"pytest (\S+)/tests/integration", proc.stdout)


def script_order(build_id: str | None, targets: list[str]) -> list[str]:
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), *targets],
        env=env_with(build_id),
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout.split()


def test_todays_order_has_the_real_projects() -> None:
    order = todays_order()
    assert len(order) == 21
    assert "clients/aws-sdk-iam" in order


@pytest.mark.parametrize("build_id", [None, ""])
def test_without_build_id_order_is_unchanged(build_id: str | None) -> None:
    assert make_order(build_id) == todays_order()


@pytest.mark.parametrize("build_id", BUILD_IDS)
def test_build_id_runs_each_project_exactly_once(build_id: str) -> None:
    order = make_order(build_id)
    assert Counter(order) == Counter(todays_order())
    assert SKIPPED not in order


@pytest.mark.parametrize("build_id", BUILD_IDS)
def test_build_id_changes_the_order(build_id: str) -> None:
    assert make_order(build_id) != todays_order()


@pytest.mark.parametrize("build_id", BUILD_IDS)
def test_same_build_id_gives_same_order(build_id: str) -> None:
    assert make_order(build_id) == make_order(build_id)


def test_different_build_ids_give_different_orders() -> None:
    assert make_order(BUILD_IDS[0]) != make_order(BUILD_IDS[1])


def test_jobs_and_keep_going_are_kept() -> None:
    proc = dry_run(BUILD_IDS[0])
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert re.search(r"make --no-print-directory -k -j4 ", proc.stdout)
    assert len(make_order(BUILD_IDS[0], "INTEGRATION_JOBS=2")) == 21


def test_command_line_skip_list_is_honored() -> None:
    skip = f"INTEGRATION_SKIP={SKIPPED} clients/aws-sdk-sts"
    order = make_order(BUILD_IDS[0], skip)
    assert Counter(order) == Counter(
        p for p in todays_order() if p != "clients/aws-sdk-sts"
    )


def test_command_line_project_list_is_honored() -> None:
    chosen = "INTEGRATION_PROJECTS=clients/aws-sdk-sts clients/aws-sdk-sns"
    order = make_order(BUILD_IDS[0], chosen)
    assert sorted(order) == ["clients/aws-sdk-sns", "clients/aws-sdk-sts"]


@pytest.mark.parametrize(
    "template",
    [
        "x:$(touch {m})",
        "x:`touch {m}`",
        'x:"; touch {m}; "',
        "x:'; touch {m}; '",
        "x:$(shell touch {m})",
        "x:${{shell touch {m}}}",
        "x:\ntouch {m}\n",
        "x:; touch {m} #",
    ],
)
def test_build_id_is_data_not_code(template: str, tmp_path: Path) -> None:
    marker = tmp_path / "ran"
    order = make_order(template.format(m=marker))
    assert not marker.exists()
    assert Counter(order) == Counter(todays_order())


def test_failed_order_runs_nothing() -> None:
    proc = dry_run(BUILD_IDS[0], "INTEGRATION_ORDER=false")
    assert proc.returncode != 0
    assert "pytest" not in proc.stdout
    assert "project_checks" not in proc.stdout


@pytest.mark.parametrize("build_id", [None, *BUILD_IDS])
def test_script_returns_each_target_once(build_id: str | None) -> None:
    # make runs a repeated goal once, so the make checks alone cannot see a
    # target that the script repeats.
    targets = todays_order()
    assert Counter(script_order(build_id, targets)) == Counter(targets)


def test_orders_spread_across_builds() -> None:
    # The first INTEGRATION_JOBS projects start together; across builds they
    # differ, which a fixed order or a rotation of one order would not give.
    targets = todays_order()
    firsts = {
        frozenset(script_order(f"p:{i:08x}-0000", targets)[:4]) for i in range(60)
    }
    assert len(firsts) >= 50
