#!/usr/bin/env python
# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""Runs import-hygiene, import-deprecations and import-side-effects from one probe pass."""

import import_deprecations
import import_hygiene
import import_side_effects
from _common import main_all

if __name__ == "__main__":
    main_all(
        [
            ("import hygiene", import_hygiene.check),
            ("import deprecations", import_deprecations.check),
            ("import side effects", import_side_effects.check),
        ]
    )
