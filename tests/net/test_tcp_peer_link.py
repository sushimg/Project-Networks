# test_tcp_peer_link.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Checks TcpPeerLink over real localhost sockets."""

from __future__ import annotations

import queue
import socket
from collections.abc import Iterator

import pytest

from tcpgame.net import MessageCodec, TcpPeerLink, accept_one, connect, listen
from tcpgame.ports import LinkClosed, LinkMessage, Refusal, Settings
from tcpgame.protocol import TcpGameError


@pytest.fixture
def sockets() -> Iterator[tuple[socket.socket, socket.socket]]:
    """Returns the two ends of one localhost connection."""
    listener = listen("127.0.0.1", 0)
    client = connect("127.0.0.1", listener.getsockname()[1], 2)
    server = accept_one(listener)
    yield server, client
    server.close()
    client.close()


def _started(end: socket.socket) -> tuple[TcpPeerLink, queue.SimpleQueue[LinkMessage]]:
    """Starts a link that queues what it receives."""
    link = TcpPeerLink(end, MessageCodec())
    inbox: queue.SimpleQueue[LinkMessage] = queue.SimpleQueue()
    link.start(inbox.put)
    return link, inbox


@pytest.mark.medium
def test_messages_arrive_in_order_and_before_the_close(
    sockets: tuple[socket.socket, socket.socket],
) -> None:
    """Checks that closing right after sending loses nothing."""
    server, server_inbox = _started(sockets[0])
    client, client_inbox = _started(sockets[1])

    server.send(Settings(60))
    server.send(Refusal(0, "last words"))
    server.close()
    server.close()

    assert client_inbox.get(timeout=5) == Settings(60)
    assert client_inbox.get(timeout=5) == Refusal(0, "last words")
    assert isinstance(client_inbox.get(timeout=5), LinkClosed)
    assert server_inbox.empty()
    client.close()


@pytest.mark.medium
@pytest.mark.parametrize("data", [b"garbage\n", b"half a message", b"x" * 70000])
def test_bad_input_is_delivered_as_one_link_closed(
    sockets: tuple[socket.socket, socket.socket], data: bytes
) -> None:
    """Checks a bad line, a cut line and an endless line."""
    link, inbox = _started(sockets[0])
    sockets[1].sendall(data)
    sockets[1].shutdown(socket.SHUT_WR)

    assert isinstance(inbox.get(timeout=5), LinkClosed)
    link.send(Settings(1))
    link.close()
    assert inbox.empty()


@pytest.mark.medium
def test_connecting_to_nobody_reports_one_error() -> None:
    """Checks the message when no server listens."""
    listener = listen("127.0.0.1", 0)
    port = listener.getsockname()[1]
    listener.close()

    with pytest.raises(TcpGameError, match="cannot connect"):
        connect("127.0.0.1", port, 0.1)


@pytest.mark.medium
def test_a_port_in_use_reports_one_error() -> None:
    """Checks the message when the address is taken."""
    with listen("127.0.0.1", 0) as listener, pytest.raises(TcpGameError, match="cannot listen"):
        listen("127.0.0.1", listener.getsockname()[1])
