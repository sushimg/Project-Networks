# connection_analyzer.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares the query for a side's legal next values."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

from tcpgame.protocol.send_constraints import SendConstraints
from tcpgame.protocol.side import Side
from tcpgame.protocol.transmission import Transmission


class ConnectionAnalyzer(Protocol):
    """Derives send constraints from a history without keeping state."""

    def constraints(self, history: Sequence[Transmission], sender: Side) -> SendConstraints:
        """Returns what ``sender`` may legally send after ``history``."""
        ...
