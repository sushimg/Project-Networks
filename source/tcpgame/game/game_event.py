# game_event.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares the closed set of events that change a match."""

from __future__ import annotations

from dataclasses import dataclass
from typing import final

from tcpgame.protocol import Packet, Side


@final
@dataclass(frozen=True, slots=True)
class PacketSent:
    """Holds a normal packet sent by ``side``."""

    side: Side
    packet: Packet


@final
@dataclass(frozen=True, slots=True)
class ErrorDeclared:
    """Holds an ERROR notification sent by ``side``."""

    side: Side


@final
@dataclass(frozen=True, slots=True)
class ResponseTimedOut:
    """Holds the expiry of the response time of ``side``; only the server creates it."""

    side: Side


@final
@dataclass(frozen=True, slots=True)
class MatchEnded:
    """Holds the decision of ``side`` to end the game."""

    side: Side


GameEvent = PacketSent | ErrorDeclared | ResponseTimedOut | MatchEnded
