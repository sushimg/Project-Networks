# line_codec.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares the translation between link messages and lines of bytes."""

from __future__ import annotations

from typing import Protocol

from tcpgame.ports import LinkMessage


class LineCodec(Protocol):
    """Writes a message as one line and reads it back."""

    def encode(self, message: LinkMessage) -> bytes:
        """Returns the line of ``message``, newline included.

        Raises:
            TcpGameError: the message is never sent over a link.
        """
        ...

    def decode(self, line: bytes) -> LinkMessage:
        """Returns the message of ``line``.

        Raises:
            TcpGameError: the line is not one valid message.
        """
        ...
