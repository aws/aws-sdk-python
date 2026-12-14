#  Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
#  SPDX-License-Identifier: Apache-2.0

import json
import os
import sys
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from aws_credentials_sso._token import token_cache_path

SESSION_NAME = "my-sso"
SSO_REGION = "us-east-1"
START_URL = "https://my-sso-portal.awsapps.com/start"
ACCOUNT_ID = "123456789012"
ROLE_NAME = "SsoRole"

SSO_SESSION_SECTION = (
    f"[sso-session {SESSION_NAME}]\n"
    f"sso_region = {SSO_REGION}\n"
    f"sso_start_url = {START_URL}\n"
)
SSO_PROFILE_KEYS = (
    f"sso_session = {SESSION_NAME}\n"
    f"sso_account_id = {ACCOUNT_ID}\n"
    f"sso_role_name = {ROLE_NAME}\n"
)


@pytest.fixture(autouse=True)
def isolated_environment(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> pytest.MonkeyPatch:
    """Hide the developer's AWS configuration, so only the test's sources exist."""
    for name in os.environ:
        if name.startswith("AWS_"):
            monkeypatch.delenv(name)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("AWS_CONFIG_FILE", str(tmp_path / "config"))
    monkeypatch.setenv("AWS_SHARED_CREDENTIALS_FILE", str(tmp_path / "credentials"))
    return monkeypatch


@pytest.fixture
def cache_token() -> Callable[..., Path]:
    """Cache a token for the test's sso-session, returning the file's path.

    ``expires_in`` is how long the token is still valid; ``refreshable`` adds
    the client registration and refresh token the OIDC refresh needs.
    """

    def _cache(
        *, access_token: str, expires_in: timedelta, refreshable: bool = False
    ) -> Path:
        expires_at = (datetime.now(UTC) + expires_in).strftime("%Y-%m-%dT%H:%M:%SZ")
        token = {
            "accessToken": access_token,
            "expiresAt": expires_at,
            "region": SSO_REGION,
            "startUrl": START_URL,
        }
        if refreshable:
            token |= {
                "clientId": "client-id",
                "clientSecret": "client-secret",
                "refreshToken": "cached-refresh-token",
                "registrationExpiresAt": "2999-01-01T00:00:00Z",
            }
        path = token_cache_path(SESSION_NAME)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(token))
        return path

    return _cache


@pytest.fixture
def credential_process(tmp_path: Path) -> str:
    """Return a credential_process command that prints static credentials."""
    process = tmp_path / "credential_process.py"
    process.write_text(
        "import json\n"
        "print(json.dumps({'Version': 1, 'AccessKeyId': 'PROCESS_AKID',"
        " 'SecretAccessKey': 'SECRET'}))\n"
    )
    return f"{sys.executable} {process}"
