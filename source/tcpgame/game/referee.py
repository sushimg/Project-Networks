# referee.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares the deterministic rules engine."""

from __future__ import annotations

from typing import Protocol

from tcpgame.game.game_event import GameEvent
from tcpgame.game.match_state import MatchState
from tcpgame.game.outcome import Outcome


class Referee(Protocol):
    """Turns a state and an event into the next state; equal inputs give equal outputs."""

    def initial_state(self) -> MatchState:
        """Returns the state before the first packet."""
        ...

    def permits(self, state: MatchState, event: GameEvent) -> bool:
        """Returns whether ``event`` may happen now; an impossible packet is still permitted."""
        ...

    def apply(self, state: MatchState, event: GameEvent) -> Outcome:
        """Returns the outcome of ``event``.

        Raises:
            TcpGameError: ``permits`` is false for this state and event.
        """
        ...
