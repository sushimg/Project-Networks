# window_shrink_rule.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Holds rule WND-1: the window closes only as data fills the buffer."""

from __future__ import annotations

from typing import final

from tcpgame.protocol.packet import Packet
from tcpgame.protocol.send_constraints import SendConstraints
from tcpgame.protocol.validity_rule import ValidityRule
from tcpgame.protocol.violation import Violation


@final
class WindowShrinkRule(ValidityRule):
    """Refuses a window that shrank by more than the newly acknowledged data."""

    def check(self, packet: Packet, constraints: SendConstraints) -> Violation | None:
        """Returns a violation when the advertised window is too small."""
        minimum = constraints.min_rwnd(packet.ack)
        if packet.rwnd >= minimum:
            return None
        return Violation("WND-1", f"rwnd {packet.rwnd} is below the minimum {minimum}")
