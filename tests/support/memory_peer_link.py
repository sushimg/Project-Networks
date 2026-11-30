# memory_peer_link.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Joins two peers in memory."""

from __future__ import annotations

from collections.abc import Callable

from tcpgame.ports import LinkClosed, LinkMessage


class MemoryPeerLink:
    """Delivers to its twin synchronously; a ``PeerLink``."""

    def __init__(self) -> None:
        """Creates an unconnected end."""
        self._twin: MemoryPeerLink | None = None
        self._deliver: Callable[[LinkMessage], None] | None = None
        self._backlog: list[LinkMessage] = []

    @classmethod
    def pair(cls) -> tuple[MemoryPeerLink, MemoryPeerLink]:
        """Returns two connected ends."""
        first, second = cls(), cls()
        first._twin, second._twin = second, first
        return first, second

    def start(self, deliver: Callable[[LinkMessage], None]) -> None:
        """Delivers the waiting messages, then every new one."""
        self._deliver = deliver
        while self._backlog:
            deliver(self._backlog.pop(0))

    def send(self, message: LinkMessage) -> None:
        """Hands ``message`` to the twin."""
        if self._twin is not None:
            self._twin._receive(message)

    def close(self) -> None:
        """Tells the twin once that the link ended."""
        twin, self._twin = self._twin, None
        if twin is not None:
            twin._twin = None
            twin._receive(LinkClosed("peer closed"))

    def _receive(self, message: LinkMessage) -> None:
        """Delivers now, or keeps the message until ``start``."""
        if self._deliver is None:
            self._backlog.append(message)
        else:
            self._deliver(message)
