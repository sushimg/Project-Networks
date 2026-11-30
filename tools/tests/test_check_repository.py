# test_check_repository.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See skills/LICENSE. Path set by init.
"""Tests the rules of check_repository."""

from __future__ import annotations

import unittest
from pathlib import Path

from tools.check_repository import (
    K_BACKLOG,
    K_CHANGELOG,
    Page,
    rule_backlog,
    rule_changelog,
    rule_links,
    rule_skill,
)

K_HERE = Path(__file__).resolve().parent
K_HEAD = (
    "Next ID: B-3",
    "| ID | Pri | State | Title | Done when |",
    "| --- | --- | --- | --- | --- |",
)


K_GOOD_ENTRY = "- 2026-09-15 — matter: Reserved the list (`list.hpp`)."


def changelog(*lines: str) -> Page:
    """Returns a changelog page holding the given lines."""
    return Page(K_HERE, K_CHANGELOG, ("# Changelog", "") + lines)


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

    def test_well_formed_changelog_is_accepted(self) -> None:
        """Reports nothing for entries newest first under the two allowed sections."""
        page = changelog(
            "## Unreleased",
            "",
            K_GOOD_ENTRY,
            "- 2026-09-14 — repo: Added the hooks (`tools/hooks/`, `AGENTS.md`).",
            "",
            "## v0.3.0 — 2026-09-01",
            "",
            "- 2026-08-28 — render: Fixed the exposure (`star.vert`).",
        )

        self.assertEqual([], list(rule_changelog(page)))

    def test_each_malformed_entry_is_reported(self) -> None:
        """Reports one finding per bad entry."""
        entries = (
            "- 2026-09-15 matter: Reserved the list (`list.hpp`).",
            "- 2026-09-15 — matter: reserved the list (`list.hpp`).",
            "- 2026-09-15 — matter: Reserved the list.",
            "- 2026-13-15 — matter: Reserved the list (`list.hpp`).",
            "- 2026-09-15 — matter: Reserved the list (`a`, `b`, `c`, `d`, `e`, `f`).",
            "- 2026-09-15 — matter: Reserved " + "x" * 240 + " (`list.hpp`).",
            "* 2026-09-15 — matter: Reserved the list (`list.hpp`).",
        )
        for entry in entries:
            with self.subTest(entry=entry):
                found = list(rule_changelog(changelog("## Unreleased", entry)))
                self.assertEqual(1, len(found), found)

    def test_older_entry_above_a_newer_one_is_reported(self) -> None:
        """Reports the newer entry, which is out of order."""
        page = changelog(
            "## Unreleased",
            "- 2026-09-14 — repo: Added the hooks (`tools/hooks/`).",
            K_GOOD_ENTRY,
        )

        found = list(rule_changelog(page))

        self.assertEqual(
            ["docs/reference/CHANGELOG.md:5: rule_changelog: entries are newest first"], found
        )

    def test_missing_unreleased_section_is_reported(self) -> None:
        """Reports the first section when it is a release."""
        page = changelog("## v0.2.0 — 2026-08-01", K_GOOD_ENTRY)

        self.assertEqual(1, len(list(rule_changelog(page))))

    def test_bad_release_heading_and_old_release_are_reported(self) -> None:
        """Reports a heading without its date and a second release kept."""
        page = changelog("## Unreleased", "## v0.3.0", "## v0.2.0 — 2026-08-01")

        self.assertEqual(2, len(list(rule_changelog(page))))

    def test_other_pages_are_not_read_as_a_changelog(self) -> None:
        """Ignores any page but the changelog."""
        page = Page(K_HERE, "docs/README.md", ("## Anything", "- a list item"))

        self.assertEqual([], list(rule_changelog(page)))
