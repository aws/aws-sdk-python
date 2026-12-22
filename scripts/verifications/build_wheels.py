#!/usr/bin/env python
# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""Builds a wheel of every package into the given directory, for the checks that read them.

Usage: build_wheels.py DEST
"""

import sys
from pathlib import Path

from _common import build_wheels

if __name__ == "__main__":
    dest = Path(sys.argv[1])
    dest.mkdir(parents=True, exist_ok=True)
    print(f"built {len(build_wheels(dest))} wheel(s) into {dest}")
