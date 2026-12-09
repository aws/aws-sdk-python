#  Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
#  SPDX-License-Identifier: Apache-2.0

import os
from pathlib import Path

import pytest

REGION = "us-west-2"
"""The region every test starts with, since STS has no default region."""


@pytest.fixture(autouse=True)
def isolated_aws_environment(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Keep the machine's AWS environment and config files out of every test.

    ``AWS_REGION`` is set, so a resolver created without a region still has one.
    Tests of a missing region, or of a profile's region, unset it.
    """
    for name in [name for name in os.environ if name.startswith("AWS_")]:
        monkeypatch.delenv(name)
    monkeypatch.setenv("AWS_CONFIG_FILE", str(tmp_path / "missing-config"))
    monkeypatch.setenv("AWS_SHARED_CREDENTIALS_FILE", str(tmp_path / "missing-creds"))
    monkeypatch.setenv("AWS_REGION", REGION)
