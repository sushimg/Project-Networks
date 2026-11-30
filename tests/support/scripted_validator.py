# scripted_validator.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Judges packets from a fixed list, for tests of the rules engine."""

from __future__ import annotations

from collections.abc import Sequence

from tcpgame.protocol import Packet, Transmission, Violation


class ScriptedValidator:
    """Rejects exactly the packets it was given; a ``PacketValidator``."""

    def __init__(self, impossible: Sequence[Packet] = ()) -> None:
        """Keeps the packets to reject."""
        self._impossible = frozenset(impossible)

    def violations(
        self,
        history: Sequence[Transmission],
        candidate: Transmission,
    ) -> tuple[Violation, ...]:
        """Returns one violation for a listed packet."""
        if candidate.packet in self._impossible:
            return (Violation("scripted", "listed as impossible"),)
        return ()
