# acknowledgment_rule.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Holds rule ACK-1: acks are cumulative and cover only data that arrived."""

from __future__ import annotations

from typing import final

from tcpgame.protocol.packet import Packet
from tcpgame.protocol.send_constraints import SendConstraints
from tcpgame.protocol.validity_rule import ValidityRule
from tcpgame.protocol.violation import Violation


@final
class AcknowledgmentRule(ValidityRule):
    """Refuses an ack that goes back or covers unseen data."""

    def check(self, packet: Packet, constraints: SendConstraints) -> Violation | None:
        """Returns a violation when the ack is not reachable."""
        if packet.ack in constraints.ack_choices:
            return None
        choices = ", ".join(str(choice) for choice in constraints.ack_choices)
        return Violation("ACK-1", f"ack {packet.ack} is not one of the possible acks: {choices}")
