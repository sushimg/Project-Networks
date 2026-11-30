# lecture_example.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Holds the ten packets of the example in the project document."""

from __future__ import annotations

from tcpgame.protocol import Packet, Side, Transmission

_A, _B = Side.CLIENT, Side.SERVER

K_LECTURE_EXAMPLE: tuple[Transmission, ...] = (
    Transmission(_A, Packet(seq=0, ack=0, rwnd=100, length=10)),
    Transmission(_B, Packet(seq=0, ack=10, rwnd=100, length=20)),
    Transmission(_A, Packet(seq=10, ack=20, rwnd=100, length=10)),
    Transmission(_B, Packet(seq=20, ack=10, rwnd=100, length=5)),
    Transmission(_A, Packet(seq=20, ack=25, rwnd=100, length=10)),
    Transmission(_B, Packet(seq=25, ack=10, rwnd=100, length=5)),
    Transmission(_A, Packet(seq=30, ack=30, rwnd=100, length=10)),
    Transmission(_B, Packet(seq=30, ack=10, rwnd=100, length=5)),
    Transmission(_A, Packet(seq=10, ack=35, rwnd=100, length=10)),
    Transmission(_B, Packet(seq=35, ack=20, rwnd=100, length=5)),
)
