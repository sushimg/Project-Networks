# conftest.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Gives every test the time limit of its size mark and refuses a test without one."""

from __future__ import annotations

import pytest

K_TIMEOUT_SECONDS = {"small": 1, "medium": 10, "large": 120}


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Adds the timeout of each test's size.

    Raises:
        pytest.UsageError: a test does not carry exactly one size mark.
    """
    for item in items:
        sizes = [size for size in K_TIMEOUT_SECONDS if item.get_closest_marker(size)]
        if len(sizes) != 1:
            raise pytest.UsageError(f"{item.nodeid}: mark it small, medium or large")
        item.add_marker(pytest.mark.timeout(K_TIMEOUT_SECONDS[sizes[0]]))
