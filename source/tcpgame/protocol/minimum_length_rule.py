# minimum_length_rule.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Holds rule LEN-1: a packet carries data."""

from __future__ import annotations

from typing import final

from tcpgame.protocol.packet import Packet
from tcpgame.protocol.send_constraints import SendConstraints
from tcpgame.protocol.validity_rule import ValidityRule
from tcpgame.protocol.violation import Violation


@final
class MinimumLengthRule(ValidityRule):
    """Refuses a length below one."""

    def check(self, packet: Packet, constraints: SendConstraints) -> Violation | None:
        """Returns a violation when the packet carries no data."""
        if packet.length >= 1:
            return None
        return Violation("LEN-1", f"length {packet.length} is below 1")
