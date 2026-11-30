# test_headers.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Checks the header checker."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.checking import headers


class HeadersTest(unittest.TestCase):
    """Checks the header rules."""

    def test_bare_file_is_reported(self) -> None:
        """Reports a file with neither header nor docstring."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / "source" / "unit.py"
        path.parent.mkdir(parents=True)
        path.write_text("x = 1\n", encoding="utf-8")

        self.assertEqual(len(headers.find_issues(Path(folder.name))), 2)
