#!/usr/bin/env python3
# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""Prints per-project test results in project order, then the logs of failed projects.

Usage: python scripts/test-results/report.py <results dir>...
  Each project's run leaves <project>.log and <project>.exit (exit code and seconds)
  under its suite's results dir. Exits 1 when a project failed.
"""

import re
import sys
from pathlib import Path

_SUMMARY = re.compile(r"^=+ (?P<summary>.+ in [0-9.]+s(?: \([^)]*\))?) =+$")


def main() -> int:
    runs = sorted(
        (path.relative_to(suite).with_suffix("").as_posix(), suite.name, path)
        for suite in map(Path, sys.argv[1:])
        if suite.is_dir()
        for path in suite.rglob("*.exit")
    )
    failed: list[tuple[str, Path]] = []
    for project, suite, exit_file in runs:
        code, seconds = exit_file.read_text().split()
        log = exit_file.with_suffix(".log")
        status = "ok  " if code == "0" else "FAIL"
        print(f"{status} {project} {suite} ({seconds}s): {_summary(log)}")
        if code != "0":
            failed.append((f"{project} {suite}", log))
    for name, log in failed:
        print(f"\n==================== {name} ====================")
        print(log.read_text(), end="")
    if failed:
        print(f"\n{len(failed)} of {len(runs)} runs failed:")
        for name, _ in failed:
            print(f"  {name}")
        return 1
    return 0


def _summary(log: Path) -> str:
    for line in reversed(log.read_text().splitlines()):
        if match := _SUMMARY.match(line):
            return match["summary"]
    return "no pytest summary"


if __name__ == "__main__":
    sys.exit(main())
