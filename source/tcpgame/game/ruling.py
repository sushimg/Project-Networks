# ruling.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares a scoring decision."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from typing import final

from tcpgame.protocol import Side, Transmission


class RulingKind(Enum):
    """Names every way the score can change."""

    ERROR_CAUGHT = auto()
    ERROR_REPORTED = auto()
    ERROR_UNNOTICED = auto()
    WRONG_ERROR = auto()
    TIMEOUT = auto()


@final
@dataclass(frozen=True, slots=True)
class Ruling:
    """Holds one announced decision: its kind, the points and what it cancels."""

    kind: RulingKind
    points: tuple[tuple[Side, int], ...]
    cancelled: tuple[Transmission, ...] = ()
