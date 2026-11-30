# match_record.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares one committed step of a match."""

from __future__ import annotations

from dataclasses import dataclass
from typing import final

from tcpgame.game import GameEvent, PublicState, Ruling


@final
@dataclass(frozen=True, slots=True)
class MatchRecord:
    """Holds one committed event, when it happened and what it changed."""

    index: int
    at_seconds: float
    event: GameEvent
    state: PublicState
    rulings: tuple[Ruling, ...]
