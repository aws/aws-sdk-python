#  Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
#  SPDX-License-Identifier: Apache-2.0

import json
import os
from collections.abc import Callable, Mapping
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

import pytest
from aws_credentials_sso._token import token_cache_path
from smithy_aws_core.config.file_parser import Section, StandardizedOutput
from smithy_aws_core.config.merged_config import MergedConfig

type Mode = Literal["sync", "async"]

SESSION_NAME = "admin"
SSO_REGION = "us-west-2"
START_URL = "https://d-abc123.awsapps.com/start"
ACCOUNT_ID = "123456789012"
ROLE_NAME = "SampleRole"
NOW = datetime(2021, 12, 25, 13, 30, tzinfo=UTC)


@pytest.fixture(autouse=True)
def isolated_aws_environment(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Keep the machine's AWS environment, config files and token cache out."""
    for name in [name for name in os.environ if name.startswith("AWS_")]:
        monkeypatch.delenv(name)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("AWS_CONFIG_FILE", str(tmp_path / "missing-config"))
    monkeypatch.setenv("AWS_SHARED_CREDENTIALS_FILE", str(tmp_path / "missing-creds"))


@pytest.fixture(params=["sync", "async"])
def mode(request: pytest.FixtureRequest) -> Mode:
    return request.param


@pytest.fixture
def frozen_now(monkeypatch: pytest.MonkeyPatch) -> Callable[[datetime], None]:
    """Pin the package's clock, returning a function that moves it."""

    def set_now(now: datetime) -> None:
        monkeypatch.setattr("aws_credentials_sso._token._utcnow", lambda: now)

    set_now(NOW)
    return set_now


@pytest.fixture
def write_cached_token() -> Callable[..., Path]:
    """Write a token to the cache for a session, returning the file's path."""

    def _write(data: Mapping[str, Any] | str, session_name: str = SESSION_NAME) -> Path:
        path = token_cache_path(session_name)
        path.parent.mkdir(parents=True)
        path.write_text(data if isinstance(data, str) else json.dumps(data))
        return path

    return _write


@pytest.fixture
def merged_config() -> Callable[..., MergedConfig]:
    def _build(
        profiles: Mapping[str, Mapping[str, str]],
        sso_sessions: Mapping[str, Mapping[str, str]] | None = None,
    ) -> MergedConfig:
        def sections(data: Mapping[str, Mapping[str, str]]) -> dict[str, Section]:
            return {
                name: Section(properties=dict(properties))
                for name, properties in data.items()
            }

        return MergedConfig(
            StandardizedOutput(
                profiles=sections(profiles), sso_sessions=sections(sso_sessions or {})
            ),
            StandardizedOutput(),
        )

    return _build
