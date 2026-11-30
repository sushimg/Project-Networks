# scripted_analyzer.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Answers constraint queries from fixed values."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from tcpgame.protocol import SendConstraints, Side, Transmission


class ScriptedAnalyzer:
    """Returns a fixed answer per side; a ``ConnectionAnalyzer``."""

    def __init__(self, answers: Mapping[Side, SendConstraints]) -> None:
        """Keeps the answer of each side."""
        self._answers = dict(answers)

    def constraints(self, history: Sequence[Transmission], sender: Side) -> SendConstraints:
        """Returns the fixed answer of ``sender``."""
        return self._answers[sender]
