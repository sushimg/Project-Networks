# sequence_rule.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Holds rule SEQ-1: bytes are numbered continuously."""

from __future__ import annotations

from typing import final

from tcpgame.protocol.packet import Packet
from tcpgame.protocol.send_constraints import SendConstraints
from tcpgame.protocol.validity_rule import ValidityRule
from tcpgame.protocol.violation import Violation


@final
class SequenceRule(ValidityRule):
    """Refuses any sequence number but the one Go-Back-N allows."""

    def check(self, packet: Packet, constraints: SendConstraints) -> Violation | None:
        """Returns a violation when the sequence number is not the next one."""
        if packet.seq == constraints.next_seq:
            return None
        return Violation(
            "SEQ-1",
            f"seq {packet.seq} is not {constraints.next_seq}; going back needs three "
            "duplicate acks",
        )
