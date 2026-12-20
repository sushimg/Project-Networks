# packet_source.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares how the machine chooses the packet of its turn."""

from __future__ import annotations

from typing import Protocol

from tcpgame.protocol import Packet, SendConstraints


class PacketSource(Protocol):
    """Chooses a possible packet from what a side may legally send."""

    def build(self, constraints: SendConstraints) -> Packet | None:
        """Returns a possible packet, or None when the machine stays silent."""
        ...
