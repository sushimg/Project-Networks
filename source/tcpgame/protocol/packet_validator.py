# packet_validator.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares the check of one packet against the history."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

from tcpgame.protocol.transmission import Transmission
from tcpgame.protocol.violation import Violation


class PacketValidator(Protocol):
    """Judges packets without keeping state."""

    def violations(
        self,
        history: Sequence[Transmission],
        candidate: Transmission,
    ) -> tuple[Violation, ...]:
        """Returns every rule ``candidate`` breaks; an empty tuple means it is possible."""
        ...
