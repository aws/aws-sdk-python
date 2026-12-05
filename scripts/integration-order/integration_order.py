#!/usr/bin/env python
# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""Prints the given make targets in the order this build runs them.

In CodeBuild the order is a shuffle seeded by ``CODEBUILD_BUILD_ID``, so builds
that share a test account and start together usually start on different
projects, instead of all calling the same services first. The same build id
always gives the same order. With no build id the targets keep the order they
are given in.

The build id is read from the environment, never from the command line, so no
shell or make ever expands it.

Usage: integration_order.py TARGET...
"""

import hashlib
import os
import sys


def main() -> int:
    print(" ".join(order(sys.argv[1:], os.environ.get("CODEBUILD_BUILD_ID", ""))))
    return 0


def order(targets: list[str], seed: str) -> list[str]:
    """Return the targets sorted by a hash of the seed and each target."""
    if not seed:
        return targets
    return sorted(
        targets, key=lambda t: hashlib.sha256(f"{seed}\0{t}".encode()).digest()
    )


if __name__ == "__main__":
    sys.exit(main())
