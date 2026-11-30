# headers.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Checks the license header, the module docstring and forbidden comment markers."""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

K_FOLDERS = ("source", "tests", "tools")
K_MARKER = re.compile(r"#\s*(TODO|FIXME|HACK|XXX)\b")


def find_issues(root: Path) -> list[str]:
    """Returns one line per file that breaks a header or comment rule."""
    issues: list[str] = []
    for folder in K_FOLDERS:
        for path in sorted((root / folder).rglob("*.py")):
            text = path.read_text(encoding="utf-8")
            where = path.relative_to(root).as_posix()
            head = text.splitlines()[:5]
            if len(head) < 5 or head[0] != f"# {path.name}" or "Copyright (c)" not in head[2]:
                issues.append(f"{where}: license header is missing or names another file")
            if ast.get_docstring(ast.parse(text)) is None:
                issues.append(f"{where}: no module docstring")
            for number, line in enumerate(text.splitlines(), start=1):
                if K_MARKER.search(line):
                    issues.append(f"{where}:{number}: use 'backlog add' instead of a marker")
    return issues


def main() -> int:
    """Prints each finding of this repository and returns 1 when there is one."""
    issues = find_issues(Path(__file__).resolve().parents[2])
    for issue in issues:
        print(issue)
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
