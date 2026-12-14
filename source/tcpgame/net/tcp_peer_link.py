# tcp_peer_link.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Carries link messages over one connected socket."""

from __future__ import annotations

import contextlib
import logging
import socket
import threading
from collections.abc import Callable
from typing import final

from tcpgame.net.line_codec import LineCodec
from tcpgame.net.message_codec import K_MAX_LINE_BYTES
from tcpgame.ports import LinkClosed, LinkMessage, PeerLink
from tcpgame.protocol import TcpGameError

K_LOGGER = logging.getLogger("tcpgame.net")
K_CLOSE_WAIT_SECONDS = 1.0


@final
class TcpPeerLink(PeerLink):
    """Reads lines on its own thread and reports every failure as one ``LinkClosed``."""

    def __init__(self, connection: socket.socket, codec: LineCodec) -> None:
        """Takes ownership of ``connection``."""
        self._connection = connection
        self._codec = codec
        self._deliver: Callable[[LinkMessage], None] | None = None
        self._reader: threading.Thread | None = None
        self._send_lock = threading.Lock()
        self._state_lock = threading.Lock()
        self._is_closed = False
        self._has_failed = False

    def start(self, deliver: Callable[[LinkMessage], None]) -> None:
        """Begins reading and calls ``deliver`` for each message.

        Raises:
            TcpGameError: the link was started before.
        """
        if self._reader is not None:
            raise TcpGameError("the link is already started")
        self._deliver = deliver
        self._reader = threading.Thread(target=self._read, name="peer-reader", daemon=True)
        self._reader.start()

    def send(self, message: LinkMessage) -> None:
        """Sends one message; a socket failure is delivered as ``LinkClosed``."""
        line = self._codec.encode(message)
        try:
            with self._send_lock:
                self._connection.sendall(line)
        except OSError as error:
            self._fail(f"sending failed: {error}")

    def close(self) -> None:
        """Closes after the peer has had a moment to read what was sent."""
        with self._state_lock:
            if self._is_closed:
                return
            self._is_closed = True
        with contextlib.suppress(OSError):
            self._connection.shutdown(socket.SHUT_WR)
        self._join_reader()
        with contextlib.suppress(OSError):
            self._connection.shutdown(socket.SHUT_RDWR)
        self._connection.close()
        self._join_reader()

    def _join_reader(self) -> None:
        """Waits for the reader thread, but never for itself."""
        if self._reader is not None and self._reader is not threading.current_thread():
            self._reader.join(K_CLOSE_WAIT_SECONDS)

    def _read(self) -> None:
        """Delivers each line until the stream ends or breaks."""
        try:
            with self._connection.makefile("rb") as stream:
                while True:
                    line = stream.readline(K_MAX_LINE_BYTES + 1)
                    if not line:
                        self._fail("the other program closed the connection")
                        return
                    if not line.endswith(b"\n"):
                        self._fail("a message was too long or cut off")
                        return
                    self._hand_over(self._codec.decode(line))
        except TcpGameError as error:
            self._fail(f"bad message: {error}")
        except OSError as error:
            self._fail(f"the connection broke: {error}")

    def _fail(self, reason: str) -> None:
        """Delivers ``LinkClosed`` once, unless this side closed the link."""
        with self._state_lock:
            if self._is_closed or self._has_failed:
                return
            self._has_failed = True
        K_LOGGER.debug("link closed: %s", reason)
        self._hand_over(LinkClosed(reason))

    def _hand_over(self, message: LinkMessage) -> None:
        """Passes ``message`` to the receiver given to ``start``."""
        if self._deliver is not None:
            self._deliver(message)
