# timeline.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares everything the graph shows, without any drawing."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import final

from tcpgame.game import Score
from tcpgame.timeline.arrow import Arrow


@final
@dataclass(frozen=True, slots=True)
class Note:
    """Holds the text of one ruling beside its row."""

    row: int
    text: str


@final
@dataclass(frozen=True, slots=True)
class Timeline:
    """Holds the rows, the notes and the score after the last one."""

    arrows: tuple[Arrow, ...] = ()
    notes: tuple[Note, ...] = ()
    score: Score = field(default_factory=Score)
