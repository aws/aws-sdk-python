# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""Pares copies of all clients, reports the disk they need, and runs their functional suites against the copies."""

import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from aws_sdk_lambda_function_builder import PareResult, pare

_REPO = Path(__file__).resolve().parents[2]
_JOBS = min(8, os.cpu_count() or 1)

# CAUTION: the import location check keeps a passing run from meaning the unpared editable install was tested.
_RUNNER = """
import importlib
import sys

import pytest

module, root, *args = sys.argv[1:]
location = importlib.import_module(module).__file__
if not location.startswith(root):
    sys.exit(f"{module} imported from {location}, not the pared copy")
sys.exit(pytest.main(args))
"""


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="pared-") as directory:
        root = Path(directory)
        result = _pare_copies(root)
        _print_report(result)
        problems = _problems(result, root)
        failures = _run_suites(root)
    for problem in problems:
        print(f"error: {problem}")
    for client, output in failures.items():
        print(f"\n== {client.name} failed pared\n{output}")
    suites = len(_functional_clients())
    print(f"\n{suites - len(failures)} of {suites} functional suites passed pared")
    return 1 if problems or failures else 0


def _pare_copies(root: Path) -> PareResult:
    for package in sorted((_REPO / "clients").glob("aws-sdk-*/src/aws_sdk_*")):
        shutil.copytree(
            package, root / package.name, ignore=shutil.ignore_patterns("__pycache__")
        )
    return pare(root)


def _print_report(result: PareResult) -> None:
    megabytes = 1_000_000
    print(
        f"pared {len(result.packages)} clients: "
        f"{result.bytes_before / megabytes:.2f} MB -> {result.bytes_after / megabytes:.2f} MB "
        f"({result.bytes_saved / megabytes:.2f} MB saved)"
    )
    for size in result.largest(10):
        print(
            f"  {size.name:42s}{size.bytes_before / megabytes:7.2f} MB -> "
            f"{size.bytes_after / megabytes:7.2f} MB"
        )
    print(flush=True)


def _problems(result: PareResult, root: Path) -> list[str]:
    problems = [f"could not pare {file}" for file in result.skipped_files]
    problems += [
        f"stub left behind: {file}"
        for pattern in ("models*.pyi", "client.pyi")
        for file in root.rglob(pattern)
    ]
    if result.bytes_after >= result.bytes_before:
        problems.append("paring did not reduce the size")
    return problems


def _run_suites(root: Path) -> dict[Path, str]:
    failures: dict[Path, str] = {}
    clients = _functional_clients()
    with ThreadPoolExecutor(max_workers=_JOBS) as pool:
        futures = {pool.submit(_run_suite, client, root): client for client in clients}
        for future in as_completed(futures):
            client = futures[future]
            returncode, output, seconds = future.result()
            # pytest exits 5 when a generated protocol test file has no cases.
            passed = returncode in (0, 5)
            print(
                f"{'ok' if passed else 'FAILED':7s}{client.name} ({seconds:.1f}s)",
                flush=True,
            )
            if not passed:
                failures[client] = output
    return failures


def _functional_clients() -> list[Path]:
    return [
        client
        for client in sorted((_REPO / "clients").glob("aws-sdk-*"))
        if any(
            "unit" not in path.parts and "integration" not in path.parts
            for path in (client / "tests").rglob("test_*.py")
        )
    ]


def _run_suite(client: Path, root: Path) -> tuple[int, str, float]:
    tests = client / "tests"
    module = next((client / "src").glob("aws_sdk_*")).name
    started = time.monotonic()
    completed = subprocess.run(
        [
            "uv",
            "run",
            "--python",
            f"{sys.version_info.major}.{sys.version_info.minor}",
            "--project",
            str(client),
            "--group",
            "test",
            "python",
            "-c",
            _RUNNER,
            module,
            str(root),
            str(tests),
            f"--ignore={tests / 'unit'}",
            f"--ignore={tests / 'integration'}",
            "-q",
            "-p",
            "no:cacheprovider",
        ],
        env={
            **{k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"},
            "PYTHONPATH": str(root),
        },
        capture_output=True,
        text=True,
        check=False,
    )
    output = (completed.stdout[-4000:] + completed.stderr[-2000:]).strip()
    return completed.returncode, output, time.monotonic() - started


if __name__ == "__main__":
    sys.exit(main())
