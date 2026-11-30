# layering.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Checks that each area imports only the areas below it."""

from __future__ import annotations

import ast
import sys
from pathlib import Path

_BASE = frozenset({"protocol", "game", "ports"})

K_ALLOWED_AREAS: dict[str, frozenset[str]] = {
    "protocol": frozenset(),
    "game": frozenset({"protocol"}),
    "ports": frozenset({"protocol", "game"}),
    "session": _BASE,
    "net": _BASE,
    "console": _BASE,
    "players": _BASE,
    "timeline": _BASE,
    "app": _BASE | {"session", "net", "console", "players", "timeline"},
}

K_ALLOWED_PACKAGES: dict[str, frozenset[str]] = {"timeline": frozenset({"matplotlib"})}


def find_issues(root: Path) -> list[str]:
    """Returns one line per forbidden import under source/tcpgame."""
    package = root / "source" / "tcpgame"
    issues: list[str] = []
    for path in sorted(package.rglob("*.py")):
        parts = path.relative_to(package).parts
        if len(parts) < 2:
            continue
        where = path.relative_to(root).as_posix()
        area = parts[0]
        if area not in K_ALLOWED_AREAS:
            issues.append(f"{where}: area '{area}' is not in K_ALLOWED_AREAS")
            continue
        for line, name in _imports(path):
            problem = _judge(area, name)
            if problem:
                issues.append(f"{where}:{line}: {problem}")
    return issues


def _imports(path: Path) -> list[tuple[int, str]]:
    """Returns the line and dotted name of every import; relative ones start with a dot."""
    found: list[tuple[int, str]] = []
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            found.extend((node.lineno, alias.name) for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            found.append((node.lineno, "." * node.level + (node.module or "")))
    return found


def _judge(area: str, name: str) -> str | None:
    """Returns why ``area`` may not import ``name``, or None."""
    if name.startswith("."):
        return "relative import"
    parts = name.split(".")
    if parts[0] != "tcpgame":
        allowed = parts[0] in sys.stdlib_module_names or parts[0] in K_ALLOWED_PACKAGES.get(
            area,
            frozenset(),
        )
        return None if allowed else f"'{area}' may not use the package '{parts[0]}'"
    target = parts[1] if len(parts) > 1 else ""
    if target == area:
        return None
    if target not in K_ALLOWED_AREAS[area]:
        return f"'{area}' may not import '{name}'"
    return f"import '{target}' through its public surface" if len(parts) > 2 else None


def main() -> int:
    """Prints each finding of this repository and returns 1 when there is one."""
    issues = find_issues(Path(__file__).resolve().parents[2])
    for issue in issues:
        print(issue)
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
