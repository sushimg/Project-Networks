# validity_rule.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares one check of a packet against the sender's constraints."""

from __future__ import annotations

from typing import Protocol

from tcpgame.protocol.packet import Packet
from tcpgame.protocol.send_constraints import SendConstraints
from tcpgame.protocol.violation import Violation


class ValidityRule(Protocol):
    """Judges one property of a packet without keeping state."""

    def check(self, packet: Packet, constraints: SendConstraints) -> Violation | None:
        """Returns why ``packet`` is impossible under this rule, or None."""
        ...
