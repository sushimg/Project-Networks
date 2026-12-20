# packet_builder.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Builds a packet that is possible under the given constraints."""

from __future__ import annotations

import random
from typing import final

from tcpgame.players.packet_source import PacketSource
from tcpgame.protocol import Packet, SendConstraints

K_PRETEND_PROBABILITY = 0.15
K_LOWEST_WINDOW = 50
"""The machine never closes the window further than this unless TCP forces it higher."""
K_USUAL_WINDOW = 100
K_LONGEST_SEGMENT = 20


@final
class PacketBuilder(PacketSource):
    """Chooses random legal values, and sometimes pretends a packet was lost."""

    def __init__(self, generator: random.Random, pretends: bool) -> None:
        """Keeps the random source and whether losses may be pretended."""
        self._random = generator
        self._pretends = pretends

    def build(self, constraints: SendConstraints) -> Packet:
        """Returns a possible packet."""
        ack = constraints.ack_choices[-1]
        has_news = len(constraints.ack_choices) > 1
        if self._pretends and has_news and self._random.random() < K_PRETEND_PROBABILITY:
            ack = constraints.ack_choices[0]
        low = max(constraints.min_rwnd(ack), K_LOWEST_WINDOW)
        rwnd = self._random.randint(low, max(low, K_USUAL_WINDOW))
        longest = max(1, min(constraints.max_length, K_LONGEST_SEGMENT))
        return Packet(constraints.next_seq, ack, rwnd, self._random.randint(1, longest))
