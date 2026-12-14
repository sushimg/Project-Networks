# __init__.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Carries link messages over TCP."""

from __future__ import annotations

from tcpgame.net.connector import accept_one, connect, listen
from tcpgame.net.line_codec import LineCodec
from tcpgame.net.message_codec import K_MAX_LINE_BYTES, MessageCodec
from tcpgame.net.tcp_peer_link import TcpPeerLink

__all__ = [
    "K_MAX_LINE_BYTES",
    "LineCodec",
    "MessageCodec",
    "TcpPeerLink",
    "accept_one",
    "connect",
    "listen",
]
