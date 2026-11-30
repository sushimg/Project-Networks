# match_state.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares the full state of a match."""

from __future__ import annotations

from dataclasses import dataclass
from typing import final

from tcpgame.game.public_state import PublicState
from tcpgame.protocol import Side


@final
@dataclass(frozen=True, slots=True)
class MatchState:
    """Holds the public state and the referee's hidden knowledge."""

    public: PublicState
    suspect_index: int | None = None
    """Index in the history of the first impossible packet not yet resolved."""
    error_barred: Side | None = None
    """The side that declared a wrong ERROR and has not sent a packet since."""
