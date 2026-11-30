# public_state.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares the part of a match that players may see."""

from __future__ import annotations

from dataclasses import dataclass
from typing import final

from tcpgame.game.score import Score
from tcpgame.protocol import Side, Transmission


@final
@dataclass(frozen=True, slots=True)
class PublicState:
    """Holds what a screen or a player may read; it never says whether a packet is valid."""

    history: tuple[Transmission, ...]
    score: Score
    obliged: Side
    """The side that loses a point when the response time expires."""
    may_act: frozenset[Side]
    is_over: bool = False
