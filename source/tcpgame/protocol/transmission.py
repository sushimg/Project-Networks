# transmission.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Pairs a packet with the side that sent it."""

from __future__ import annotations

from dataclasses import dataclass
from typing import final

from tcpgame.protocol.packet import Packet
from tcpgame.protocol.side import Side


@final
@dataclass(frozen=True, slots=True)
class Transmission:
    """Holds one entry of the connection history."""

    sender: Side
    packet: Packet
