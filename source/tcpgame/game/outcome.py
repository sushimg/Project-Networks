# outcome.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares the result of applying one event."""

from __future__ import annotations

from dataclasses import dataclass
from typing import final

from tcpgame.game.match_state import MatchState
from tcpgame.game.ruling import Ruling


@final
@dataclass(frozen=True, slots=True)
class Outcome:
    """Holds the new state and the decisions announced with it."""

    state: MatchState
    rulings: tuple[Ruling, ...] = ()
