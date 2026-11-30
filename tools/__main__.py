# __main__.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See skills/LICENSE. Path set by init.
"""Parses the repository command line: check or test."""

from __future__ import annotations

import sys
from pathlib import Path

from tools.check_repository import check_repository
from tools.run_steps import load_steps, run_steps

K_ROOT = Path(__file__).resolve().parents[1]
K_USAGE = "usage: python -m tools check|test"


def main(arguments: list[str]) -> int:
    """Runs one command and returns its exit code."""
    if arguments not in (["check"], ["test"]):
        print(K_USAGE, file=sys.stderr)
        return 2
    steps = load_steps(K_ROOT / "tools" / "steps.toml")
    failed: list[str] = []
    if arguments == ["check"]:
        issues = check_repository(K_ROOT)
        for issue in issues:
            print(issue)
        failed += ["repository"] if issues else []
    else:
        steps = [step for step in steps if step.is_test]
    failed += run_steps(K_ROOT, steps)
    print(f"FAILED: {', '.join(failed)}" if failed else "OK")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
