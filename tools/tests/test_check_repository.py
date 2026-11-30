# test_check_repository.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See skills/LICENSE. Path set by init.
"""Tests the rules of check_repository."""

from __future__ import annotations

import unittest
from pathlib import Path

from tools.check_repository import K_BACKLOG, Page, rule_backlog, rule_links, rule_skill

K_HERE = Path(__file__).resolve().parent
K_HEAD = (
    "Next ID: B-3",
    "| ID | Pri | State | Title | Done when |",
    "| --- | --- | --- | --- | --- |",
)


def backlog(*rows: str) -> Page:
    """Returns a backlog page holding the given rows."""
    return Page(K_HERE, K_BACKLOG, K_HEAD + rows)


K_TEST_SIZE = "small"


class CheckRepositoryTest(unittest.TestCase):
    """Tests each rule."""

    def test_well_formed_row_is_accepted(self) -> None:
        """Reports nothing."""
        self.assertEqual([], list(rule_backlog(backlog("| B-1 | P2 | open | a | b |"))))

    def test_each_malformed_row_is_reported(self) -> None:
        """Reports one finding per bad row."""
        rows = (
            "| B-1 | P2 | open | a |",
            "| X-1 | P2 | open | a | b |",
            "| B-3 | P2 | open | a | b |",
            "| B-1 | P9 | open | a | b |",
            "| B-1 | P2 | done | a | b |",
        )
        for row in rows:
            with self.subTest(row=row):
                self.assertEqual(1, len(list(rule_backlog(backlog(row)))))

    def test_skill_name_unlike_its_folder_is_reported(self) -> None:
        """Reports the name line."""
        lines = ("---", "name: b", "description: Use when x", "---")

        self.assertEqual(1, len(list(rule_skill(Page(K_HERE, "skills/a/SKILL.md", lines)))))

    def test_only_a_missing_relative_target_is_reported(self) -> None:
        """Ignores existing files, web links and code spans."""
        line = "[a](__init__.py) [b](no.md) [c](https://example.org) `[d](code.md)`"

        found = list(rule_links(Page(K_HERE, "page.md", (line,))))

        self.assertEqual(["page.md:1: rule_links: broken link no.md"], found)

    def test_target_outside_the_repository_is_reported_without_a_lookup(self) -> None:
        """Reports an existing file outside the root as leaving it."""
        line = "[a](../test_run_steps.py) [b](../../nothing.md)"

        found = list(rule_links(Page(K_HERE, "page.md", (line,))))

        self.assertEqual(
            [
                "page.md:1: rule_links: link leaves the repository: ../test_run_steps.py",
                "page.md:1: rule_links: link leaves the repository: ../../nothing.md",
            ],
            found,
        )
