# scripted_player.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Plays a fixed list of events."""

from __future__ import annotations

from collections.abc import Callable, Iterable

from tcpgame.game import GameEvent, PublicState
from tcpgame.protocol import Side


class ScriptedPlayer:
    """Submits the next listed event on each request; a ``Player``."""

    def __init__(self, events: Iterable[GameEvent]) -> None:
        """Keeps the events in order."""
        self._events = list(events)

    def request_move(
        self,
        state: PublicState,
        side: Side,
        submit: Callable[[GameEvent], None],
    ) -> None:
        """Submits one event, or stays silent when none is left."""
        if self._events:
            submit(self._events.pop(0))

    def withdraw(self) -> None:
        """Does nothing; submissions are immediate."""
