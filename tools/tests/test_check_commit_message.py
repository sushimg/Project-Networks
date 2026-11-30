# test_check_commit_message.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See skills/LICENSE. Path set by init.
"""Tests the Backlog line of a commit message."""

from __future__ import annotations

import unittest

from tools.check_commit_message import has_backlog_line


K_TEST_SIZE = "small"


class BacklogLineTest(unittest.TestCase):
    """Tests has_backlog_line."""

    def test_each_form_is_accepted(self) -> None:
        """Accepts ids and a reasoned none."""
        for line in ("Backlog: B-1", "Backlog: B-1, B-2", "Backlog: none (typo)"):
            with self.subTest(line=line):
                self.assertTrue(has_backlog_line(f"docs: x\n\n{line}\n"))

    def test_trailer_and_comment_may_follow(self) -> None:
        """Looks past git trailers and comments."""
        message = "docs: x\n\nBacklog: B-1\n\nCo-Authored-By: A <a@x.org>\n# c\n"

        self.assertTrue(has_backlog_line(message))

    def test_missing_or_reasonless_line_is_refused(self) -> None:
        """Refuses anything else."""
        for message in ("docs: x\n", "x\n\nBacklog: none\n", "Backlog: B-1\n\nmore\n"):
            with self.subTest(message=message):
                self.assertFalse(has_backlog_line(message))

    def test_docs_and_tests_lines_may_follow(self) -> None:
        """Accepts the lines the commit rules put after the Backlog line."""
        message = "fix: x\n\nBacklog: B-1\nDocs: a unchanged (r)\nTests: none (r)\n"

        self.assertTrue(has_backlog_line(message))

    def test_subjects_git_writes_are_accepted(self) -> None:
        """Lets a merge and a revert through."""
        for message in ("Merge branch 'x'\n", 'Revert "docs: x"\n'):
            with self.subTest(message=message):
                self.assertTrue(has_backlog_line(message))
