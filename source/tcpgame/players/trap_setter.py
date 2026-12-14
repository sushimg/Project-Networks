# trap_setter.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Turns a possible packet into one that is certainly impossible."""

from __future__ import annotations

import random
from dataclasses import replace
from typing import final

from tcpgame.protocol import Packet, SendConstraints

K_LARGEST_OFFSET = 20


@final
class TrapSetter:
    """Changes exactly one field to a value the constraints forbid."""

    def __init__(self, generator: random.Random) -> None:
        """Keeps the random source."""
        self._random = generator

    def spoil(self, packet: Packet, constraints: SendConstraints) -> Packet:
        """Returns ``packet`` with one forbidden value."""
        fields = ["seq", "ack", "length"]
        minimum_window = constraints.min_rwnd(packet.ack)
        if minimum_window > 0:
            fields.append("rwnd")
        field = self._random.choice(fields)
        offset = self._random.randint(1, K_LARGEST_OFFSET)
        if field == "seq":
            return replace(packet, seq=constraints.next_seq + offset)
        if field == "ack":
            return replace(packet, ack=constraints.ack_choices[-1] + offset)
        if field == "length":
            return replace(packet, length=max(0, constraints.max_length) + offset)
        return replace(packet, rwnd=max(0, minimum_window - offset))
