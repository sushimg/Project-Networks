# arrow.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares one row of the timeline."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from typing import final

from tcpgame.protocol import Side


class ArrowKind(Enum):
    """Names what a row shows."""

    PACKET = auto()
    ERROR = auto()
    TIMEOUT = auto()
    END = auto()


@final
@dataclass(frozen=True, slots=True)
class Arrow:
    """Holds one event as it is drawn."""

    row: int
    sender: Side
    kind: ArrowKind
    label: str
    is_retransmission: bool = False
    is_duplicate_ack: bool = False
    is_cancelled: bool = False
