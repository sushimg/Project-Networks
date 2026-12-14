# window_limit_rule.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Holds rule LEN-2: a sender never exceeds the advertised window."""

from __future__ import annotations

from typing import final

from tcpgame.protocol.packet import Packet
from tcpgame.protocol.send_constraints import SendConstraints
from tcpgame.protocol.validity_rule import ValidityRule
from tcpgame.protocol.violation import Violation


@final
class WindowLimitRule(ValidityRule):
    """Refuses more data than the peer's window holds."""

    def check(self, packet: Packet, constraints: SendConstraints) -> Violation | None:
        """Returns a violation when the data does not fit the window."""
        if packet.length <= constraints.max_length:
            return None
        return Violation(
            "LEN-2",
            f"length {packet.length} exceeds the {constraints.max_length} bytes "
            "the peer's window allows",
        )
