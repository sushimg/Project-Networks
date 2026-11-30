# test_layering.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Checks the layering checker."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.checking import layering


class LayeringTest(unittest.TestCase):
    """Checks which imports are reported."""

    def issues_of(self, area: str, line: str) -> list[str]:
        """Returns the findings for one import written into one area."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / "source" / "tcpgame" / area / "unit.py"
        path.parent.mkdir(parents=True)
        path.write_text(line + "\n", encoding="utf-8")
        return layering.find_issues(Path(folder.name))

    def test_upward_import_is_reported(self) -> None:
        """Rejects protocol reaching into game."""
        self.assertEqual(len(self.issues_of("protocol", "from tcpgame.game import Score")), 1)

    def test_downward_import_is_accepted(self) -> None:
        """Accepts game using protocol."""
        self.assertEqual(self.issues_of("game", "from tcpgame.protocol import Side"), [])

    def test_private_module_of_another_area_is_reported(self) -> None:
        """Requires the public surface."""
        line = "from tcpgame.protocol.side import Side"

        self.assertEqual(len(self.issues_of("game", line)), 1)

    def test_third_party_package_outside_its_area_is_reported(self) -> None:
        """Keeps matplotlib inside timeline."""
        self.assertEqual(len(self.issues_of("game", "import matplotlib")), 1)
        self.assertEqual(self.issues_of("timeline", "import matplotlib"), [])
