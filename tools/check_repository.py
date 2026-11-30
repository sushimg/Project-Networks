# check_repository.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See skills/LICENSE. Path set by init.
"""Checks the backlog table, the skill front matter and the Markdown links."""

from __future__ import annotations

import os
import re
import subprocess
import tomllib

from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path

K_BACKLOG = "docs/BACKLOG.md"
# A project adds its own with `exclude` in tools/steps.toml.
K_FOREIGN_FOLDERS = frozenset(
    {".git", ".venv", "node_modules", "target", "third_party"}
)
K_SETTINGS = "tools/steps.toml"
K_PRIORITIES = ("P0", "P1", "P2", "P3")
K_STATES = ("open", "blocked", "decision")
K_COLUMNS = 5
K_NEXT_ID = re.compile(r"^Next ID: B-(\d+)$")
K_ROW_ID = re.compile(r"^B-(\d+)$")
K_LINK = re.compile(r"\]\(([^)\s]+)\)")
K_INLINE_CODE = re.compile(r"`[^`]*`")


@dataclass(frozen=True, slots=True)
class Page:
    """Holds one Markdown file and its path from the repository root."""

    root: Path
    key: str
    lines: tuple[str, ...]


def collect(root: Path) -> list[Page]:
    """Returns every Markdown file that is neither ignored nor foreign."""
    pages = []
    foreign = K_FOREIGN_FOLDERS | _excluded(root)
    for key in _markdown_keys(root):
        if foreign.intersection(key.split("/")[:-1]):
            continue
        path = root / key
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            pages.append(Page(root, key, tuple(text.splitlines())))
    return pages


def rule_backlog(page: Page) -> Iterator[str]:
    """Yields a finding for each backlog row or "Next ID" line out of shape."""
    if page.key != K_BACKLOG:
        return
    found = [match for match in map(K_NEXT_ID.match, page.lines) if match]
    if len(found) != 1:
        yield _issue(page, 1, "rule_backlog", 'needs one "Next ID: B-<n>" line')
        return
    next_id = int(found[0][1])
    rows = [(n, line) for n, line in enumerate(page.lines, 1) if line.startswith("|")]
    seen: set[int] = set()
    # The first two table lines are the column names and the rule under them.
    for number, line in rows[2:]:
        for message in _row_problems(line, next_id, seen):
            yield _issue(page, number, "rule_backlog", message)


def rule_skill(page: Page) -> Iterator[str]:
    """Yields a finding when a SKILL.md lacks its name or its trigger."""
    parts = page.key.split("/")
    if len(parts) != 3 or parts[0] != "skills" or parts[2] != "SKILL.md":
        return
    head = page.lines[:4]
    if f"name: {parts[1]}" not in head:
        yield _issue(page, 2, "rule_skill", f'front matter needs "name: {parts[1]}"')
    if not any(line.startswith("description: Use ") for line in head):
        yield _issue(page, 3, "rule_skill", 'description must start with "Use "')


def rule_links(page: Page) -> Iterator[str]:
    """Yields a finding for each relative link that leaves the repository or has no file."""
    folder = (page.root / page.key).parent
    top = page.root.resolve()
    fenced = False
    for number, line in enumerate(page.lines, 1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            continue
        for target in K_LINK.findall(K_INLINE_CODE.sub("", line)):
            if "://" in target or target.startswith(("#", "mailto:")):
                continue
            wanted = Path(os.path.normpath(folder.resolve() / target.split("#")[0]))
            if not wanted.is_relative_to(top):
                message = f"link leaves the repository: {target}"
                yield _issue(page, number, "rule_links", message)
            elif not wanted.exists():
                yield _issue(page, number, "rule_links", f"broken link {target}")


K_RULES: tuple[Callable[[Page], Iterator[str]], ...] = (
    rule_backlog,
    rule_skill,
    rule_links,
)


def check_repository(root: Path) -> list[str]:
    """Returns the findings of every rule over every page."""
    return [issue for page in collect(root) for rule in K_RULES for issue in rule(page)]


def _excluded(root: Path) -> frozenset[str]:
    """Returns the folder names the project excludes."""
    path = root / K_SETTINGS
    if not path.is_file():
        return frozenset()
    return frozenset(tomllib.loads(path.read_text(encoding="utf-8")).get("exclude", []))


def _row_problems(line: str, next_id: int, seen: set[int]) -> Iterator[str]:
    """Yields what is wrong with one backlog row and records its id."""
    cells = [cell.strip() for cell in line.strip("|").split("|")]
    if len(cells) != K_COLUMNS or not all(cells):
        yield f"a row has {K_COLUMNS} filled columns"
        return
    match = K_ROW_ID.match(cells[0])
    if not match:
        yield f"ID {cells[0]!r} is not B-<n>"
        return
    row_id = int(match[1])
    if row_id in seen:
        yield f"{cells[0]} appears twice"
    seen.add(row_id)
    if row_id >= next_id:
        yield f"{cells[0]} is not below the Next ID B-{next_id}"
    if cells[1] not in K_PRIORITIES:
        yield f"priority {cells[1]!r} is not one of {', '.join(K_PRIORITIES)}"
    if cells[2] not in K_STATES:
        yield f"state {cells[2]!r} is not one of {', '.join(K_STATES)}"


def _markdown_keys(root: Path) -> list[str]:
    """Returns Markdown paths from git, or from disk outside a git repository."""
    command = ["git", "ls-files", "-z", "-co", "--exclude-standard", "--", "*.md"]
    if (root / ".git").exists():
        done = subprocess.run(command, cwd=root, capture_output=True, check=True)
        return sorted(key for key in done.stdout.decode("utf-8").split("\0") if key)
    return sorted(path.relative_to(root).as_posix() for path in root.rglob("*.md"))


def _issue(page: Page, line: int, rule: str, message: str) -> str:
    """Formats one finding."""
    return f"{page.key}:{line}: {rule}: {message}"
