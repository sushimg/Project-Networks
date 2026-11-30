# match_observer.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares a listener of committed events."""

from __future__ import annotations

from typing import Protocol

from tcpgame.ports.match_record import MatchRecord


class MatchObserver(Protocol):
    """Receives every record in order, for screens, logs and graphs."""

    def on_record(self, record: MatchRecord) -> None:
        """Takes one record and returns without blocking."""
        ...
