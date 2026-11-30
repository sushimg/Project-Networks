# link_message.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares the closed set of messages between the two programs."""

from __future__ import annotations

from dataclasses import dataclass
from typing import final

from tcpgame.game import GameEvent


@final
@dataclass(frozen=True, slots=True)
class Proposal:
    """Holds an event the client asks the server to commit."""

    event: GameEvent


@final
@dataclass(frozen=True, slots=True)
class Commit:
    """Holds an event the server ordered, with the digest of the resulting state."""

    index: int
    """Position among committed events, from 1."""
    event: GameEvent
    digest: str


@final
@dataclass(frozen=True, slots=True)
class LinkClosed:
    """Holds why the connection ended; produced locally, never sent."""

    reason: str


LinkMessage = Proposal | Commit | LinkClosed
