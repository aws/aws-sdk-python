# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Pytest hooks for recording integration tests."""

from recording import (
    pytest_configure as pytest_configure,
    pytest_runtest_makereport as pytest_runtest_makereport,
    recording_scope as recording_scope,
)
