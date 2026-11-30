# score.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares the score of a match."""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import final

from tcpgame.protocol import Side


@final
@dataclass(frozen=True, slots=True)
class Score:
    """Holds the points of both sides; points may be negative."""

    server: int = 0
    client: int = 0

    def of(self, side: Side) -> int:
        """Returns the points of ``side``."""
        return self.server if side is Side.SERVER else self.client

    def add(self, side: Side, points: int) -> Score:
        """Returns a score with ``points`` added to ``side``."""
        if side is Side.SERVER:
            return replace(self, server=self.server + points)
        return replace(self, client=self.client + points)
