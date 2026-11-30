# check_commit_message.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See skills/LICENSE. Path set by init.
"""Checks that a commit message ends with its Backlog line."""

from __future__ import annotations

import re
import sys
from pathlib import Path

K_BACKLOG_LINE = re.compile(r"^Backlog: (B-\d+(, B-\d+)*|none \(\S.*\))$")
# Git trailers and the Docs and Tests lines may follow the Backlog line.
K_TRAILER = re.compile(r"^([A-Za-z-]+-by|Docs|Tests): ", re.IGNORECASE)
# Git writes these subjects itself.
K_GENERATED = ("Merge ", 'Revert "')


def has_backlog_line(message: str) -> bool:
    """Returns whether the last line, trailers aside, is a Backlog line."""
    lines = [line.rstrip() for line in message.splitlines() if not line.startswith("#")]
    if lines and lines[0].startswith(K_GENERATED):
        return True
    content = [line for line in lines if line and not K_TRAILER.match(line)]
    return bool(content) and K_BACKLOG_LINE.match(content[-1]) is not None


def main(arguments: list[str]) -> int:
    """Returns 1, with the accepted forms, when the message file lacks the line."""
    if len(arguments) != 1:
        print("usage: check_commit_message.py <message file>", file=sys.stderr)
        return 2
    if has_backlog_line(Path(arguments[0]).read_text(encoding="utf-8")):
        return 0
    forms = '"Backlog: B-<n>" or "Backlog: none (<reason>)"'
    print(f"commit message must end with {forms}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
