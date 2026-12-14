# history_analyzer.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Derives what a side may send next from the history alone."""

from __future__ import annotations

from collections.abc import Sequence
from typing import final

from tcpgame.protocol.connection_analyzer import ConnectionAnalyzer
from tcpgame.protocol.connection_defaults import (
    K_DUPLICATES_BEFORE_RETRANSMIT,
    K_INITIAL_RWND,
)
from tcpgame.protocol.packet import Packet
from tcpgame.protocol.send_constraints import SendConstraints
from tcpgame.protocol.side import Side
from tcpgame.protocol.transmission import Transmission


@final
class HistoryConnectionAnalyzer(ConnectionAnalyzer):
    """Replays the history with Go-Back-N and flow control; keeps no state."""

    def constraints(self, history: Sequence[Transmission], sender: Side) -> SendConstraints:
        """Returns what ``sender`` may legally send after ``history``."""
        next_seq = self._next_seq(history, sender)
        is_blocked = self._usable_window(history, sender, next_seq) == 0
        return SendConstraints(
            next_seq=next_seq,
            ack_choices=self._ack_choices(history, sender),
            last_rwnd=self._last_rwnd(history, sender),
            max_length=self._max_length(history, sender, next_seq),
            is_blocked=is_blocked,
        )

    def _max_length(self, history: Sequence[Transmission], sender: Side, next_seq: int) -> int:
        """Returns the peer's free window, or 1 where a probe is legal, or 0."""
        usable = self._usable_window(history, sender, next_seq)
        if usable > 0:
            return usable
        peer = sender.peer
        if self._last_rwnd(history, peer) == 0:
            return 1
        peer_usable = self._usable_window(history, peer, self._next_seq(history, peer))
        return 1 if peer_usable == 0 else 0

    def _usable_window(self, history: Sequence[Transmission], sender: Side, next_seq: int) -> int:
        """Returns how many new bytes fit into the window the peer advertised last."""
        last = self._last_packet(history, sender.peer)
        ack, rwnd = (0, K_INITIAL_RWND) if last is None else (last.ack, last.rwnd)
        return max(0, ack + rwnd - next_seq)

    def _next_seq(self, history: Sequence[Transmission], sender: Side) -> int:
        """Returns the one legal sequence number, going back after three duplicate acks."""
        next_seq = 0
        highest_sent = 0
        last_ack: int | None = None
        duplicates = 0
        for transmission in history:
            packet = transmission.packet
            if transmission.sender is sender:
                next_seq = packet.seq + packet.length
                highest_sent = max(highest_sent, next_seq)
                continue
            if packet.ack != last_ack:
                last_ack, duplicates = packet.ack, 0
            elif packet.ack < highest_sent:
                # A repeat is a duplicate ack only while data is outstanding.
                duplicates += 1
            next_seq = max(next_seq, packet.ack)
            if duplicates == K_DUPLICATES_BEFORE_RETRANSMIT:
                next_seq, duplicates = packet.ack, 0
        return next_seq

    def _ack_choices(self, history: Sequence[Transmission], sender: Side) -> tuple[int, ...]:
        """Returns every ack reachable over in-order data, the previous ack first."""
        previous_ack = 0
        arrived: list[Packet] = []
        for transmission in history:
            if transmission.sender is sender:
                previous_ack = transmission.packet.ack
                arrived.clear()
            else:
                arrived.append(transmission.packet)
        reachable = {previous_ack}
        for packet in arrived:
            end = packet.seq + packet.length
            if any(packet.seq <= value < end for value in reachable):
                reachable.add(end)
        return tuple(sorted(reachable))

    def _last_rwnd(self, history: Sequence[Transmission], side: Side) -> int:
        """Returns the window ``side`` advertised last."""
        last = self._last_packet(history, side)
        return K_INITIAL_RWND if last is None else last.rwnd

    def _last_packet(self, history: Sequence[Transmission], side: Side) -> Packet | None:
        """Returns the newest packet of ``side``."""
        for transmission in reversed(history):
            if transmission.sender is side:
                return transmission.packet
        return None
