# run_steps.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See skills/LICENSE. Path set by init.
"""Runs the build and test steps listed in steps.toml."""

from __future__ import annotations

import os
import subprocess

import sys
import tomllib
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class Step:
    """Holds one command and the paths without any of which it is skipped."""

    name: str
    command: tuple[str, ...]
    requires: tuple[str, ...]
    is_test: bool


def load_steps(path: Path) -> list[Step]:
    """Returns the steps of a steps file in its order."""
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    return [
        Step(
            entry["name"],
            tuple(entry["command"]),
            _paths(entry["requires"]),
            entry.get("test", False),
        )
        for entry in data.get("step", [])
    ]


def run_steps(root: Path, steps: Sequence[Step]) -> list[str]:
    """Runs each step whose required path exists and returns the names that failed."""
    failed = []
    for step in steps:
        if not any(_exists(root, pattern) for pattern in step.requires):
            print(f"skipped {step.name}: no {' or '.join(step.requires)}")
            continue
        if _run(root, step.command) != 0:
            failed.append(step.name)
    return failed


def _paths(value: str | list[str]) -> tuple[str, ...]:
    """Returns the required paths of one path or a list."""
    return (value,) if isinstance(value, str) else tuple(value)


def _exists(root: Path, pattern: str) -> bool:
    """Returns whether a path, or any match of a glob, is there."""
    if "*" in pattern:
        return any(root.glob(pattern))
    return (root / pattern).exists()


def _run(root: Path, command: Sequence[str]) -> int:
    """Runs a command, using this interpreter for "python"."""
    program = sys.executable if command[0] == "python" else command[0]
    try:
        environment = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        done = subprocess.run(
            [program, *command[1:]], cwd=root, env=environment, check=False
        )
        return done.returncode
    except FileNotFoundError:
        print(f"not installed: {command[0]}")
        return 127
