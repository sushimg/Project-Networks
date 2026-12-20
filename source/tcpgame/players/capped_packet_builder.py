# capped_packet_builder.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Builds the machine's packets for the demo: the same answer to the same history."""

from __future__ import annotations

from typing import final

from tcpgame.players.packet_source import PacketSource
from tcpgame.protocol import K_INITIAL_RWND, Packet, SendConstraints


@final
class CappedPacketBuilder(PacketSource):
    """Accepts all data in order, keeps the window open and sends at most a set length."""

    def __init__(self, longest_length: int) -> None:
        """Keeps the longest length of a packet; it must be at least 1."""
        if longest_length < 1:
            raise ValueError("the longest length must be at least 1")
        self._longest_length = longest_length

    def build(self, constraints: SendConstraints) -> Packet | None:
        """Returns the packet of the demo rules, or None while the peer's window is closed."""
        if constraints.is_blocked:
            return None
        ack = constraints.ack_choices[-1]
        rwnd = max(K_INITIAL_RWND, constraints.min_rwnd(ack))
        length = min(self._longest_length, constraints.max_length)
        return Packet(constraints.next_seq, ack, rwnd, length)
