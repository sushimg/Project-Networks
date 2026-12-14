# connector.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Opens the one TCP connection between the two programs."""

from __future__ import annotations

import socket
import time

from tcpgame.protocol import TcpGameError

K_ACCEPT_POLL_SECONDS = 0.2
K_RETRY_SECONDS = 0.2
K_ATTEMPT_SECONDS = 2.0


def listen(host: str, port: int) -> socket.socket:
    """Returns a socket listening on ``host`` and ``port``; port 0 picks a free one.

    Raises:
        TcpGameError: the address cannot be bound.
    """
    try:
        return socket.create_server((host, port), backlog=1)
    except OSError as error:
        raise TcpGameError(f"cannot listen on {host}:{port}: {error}") from error


def accept_one(listener: socket.socket) -> socket.socket:
    """Waits for the client, closes ``listener`` and returns the connection.

    The wait is split into short steps so that Ctrl+C is noticed on every system.
    """
    with listener:
        listener.settimeout(K_ACCEPT_POLL_SECONDS)
        while True:
            try:
                connection, _ = listener.accept()
            except TimeoutError:
                continue
            return _prepare(connection)


def connect(host: str, port: int, wait_seconds: float) -> socket.socket:
    """Returns a connection to the server, retrying for ``wait_seconds``.

    Raises:
        TcpGameError: no server answered in time.
    """
    deadline = time.monotonic() + wait_seconds
    while True:
        try:
            return _prepare(socket.create_connection((host, port), timeout=K_ATTEMPT_SECONDS))
        except OSError as error:
            if time.monotonic() >= deadline:
                raise TcpGameError(f"cannot connect to {host}:{port}: {error}") from error
        time.sleep(K_RETRY_SECONDS)


def _prepare(connection: socket.socket) -> socket.socket:
    """Makes the socket blocking, prompt and able to notice a dead peer."""
    connection.settimeout(None)
    connection.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    connection.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
    return connection
