# manual_player.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Plays the events a test dictates, one per request."""

from __future__ import annotations

from collections.abc import Callable

from tcpgame.game import GameEvent, PublicState
from tcpgame.protocol import Side


class ManualPlayer:
    """Keeps the pending request until the test answers it; a ``Player``."""

    def __init__(self) -> None:
        """Starts with no request."""
        self._submit: Callable[[GameEvent], None] | None = None

    @property
    def is_asked(self) -> bool:
        """Returns whether a move is wanted now."""
        return self._submit is not None

    def request_move(
        self,
        state: PublicState,
        side: Side,
        submit: Callable[[GameEvent], None],
    ) -> None:
        """Remembers how to answer."""
        self._submit = submit

    def withdraw(self) -> None:
        """Forgets the pending request."""
        self._submit = None

    def play(self, event: GameEvent) -> None:
        """Answers the pending request with ``event``."""
        assert self._submit is not None, f"{event.side.value} was not asked for a move"
        submit, self._submit = self._submit, None
        submit(event)
