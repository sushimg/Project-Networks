# packet.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares the four values a packet carries."""

from __future__ import annotations

from dataclasses import dataclass
from typing import final


@final
@dataclass(frozen=True, slots=True)
class Packet:
    """Holds one packet as typed by a player; impossible values are representable."""

    seq: int
    ack: int
    rwnd: int
    length: int
