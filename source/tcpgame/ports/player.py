# player.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares whoever chooses the moves of one side."""

from __future__ import annotations

from collections.abc import Callable
from typing import Protocol

from tcpgame.game import GameEvent, PublicState
from tcpgame.protocol import Side


class Player(Protocol):
    """Chooses events for one side without blocking the caller."""

    def request_move(
        self,
        state: PublicState,
        side: Side,
        submit: Callable[[GameEvent], None],
    ) -> None:
        """Asks for at most one event; ``submit`` may be called from any thread."""
        ...

    def withdraw(self) -> None:
        """Cancels the pending request; the caller ignores a later ``submit`` of it."""
        ...
