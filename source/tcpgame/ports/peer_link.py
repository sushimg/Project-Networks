# peer_link.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares the connection to the other program."""

from __future__ import annotations

from collections.abc import Callable
from typing import Protocol

from tcpgame.ports.link_message import LinkMessage


class PeerLink(Protocol):
    """Carries messages to and from the peer."""

    def start(self, deliver: Callable[[LinkMessage], None]) -> None:
        """Begins calling ``deliver`` for each message, in arrival order, from any thread."""
        ...

    def send(self, message: LinkMessage) -> None:
        """Sends one message; a failure is delivered as ``LinkClosed``, never raised."""
        ...

    def close(self) -> None:
        """Closes the connection; calling it twice is allowed."""
        ...
