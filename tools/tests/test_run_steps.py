# test_run_steps.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See skills/LICENSE. Path set by init.
"""Tests the step runner."""

from __future__ import annotations

import contextlib
import io
import tempfile

import unittest
from pathlib import Path

from tools.run_steps import Step, run_steps


def step(code: int, requires: str) -> Step:
    """Returns a step that exits with ``code``."""
    command = ("python", "-c", f"raise SystemExit({code})")
    return Step("s", command, (requires,), False)


K_TEST_SIZE = "medium"


class RunStepsTest(unittest.TestCase):
    """Tests run_steps."""

    def setUp(self) -> None:
        """Creates an empty folder."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def test_failing_step_is_named(self) -> None:
        """Returns the name of the failure."""
        self.assertEqual(["s"], run_steps(self.root, [step(1, ".")]))

    def test_step_without_its_required_path_is_skipped(self) -> None:
        """Does not run the command."""
        with contextlib.redirect_stdout(io.StringIO()):
            failed = run_steps(self.root, [step(1, "absent.toml")])

        self.assertEqual([], failed)
