# test_message_codec.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Checks the message format and its refusals."""

from __future__ import annotations

import pytest

from tcpgame.game import ErrorDeclared, MatchEnded, PacketSent, ResponseTimedOut
from tcpgame.net import K_MAX_LINE_BYTES, MessageCodec
from tcpgame.ports import Commit, LinkClosed, LinkMessage, Proposal, Refusal, Settings
from tcpgame.protocol import Packet, Side, TcpGameError

K_PACKET = PacketSent(Side.CLIENT, Packet(-3, 0, 100, 10))


@pytest.mark.small
@pytest.mark.parametrize(
    "message",
    [
        Proposal(K_PACKET, 0),
        Commit(1, K_PACKET, "ab"),
        Commit(2, ErrorDeclared(Side.SERVER), "cd"),
        Commit(3, ResponseTimedOut(Side.CLIENT), "ef"),
        Proposal(MatchEnded(Side.CLIENT), 9),
        Refusal(4, "it is not your turn"),
        Settings(60),
        Settings(0.5),
    ],
)
def test_every_message_survives_a_round_trip(message: LinkMessage) -> None:
    """Checks that one line carries one message unchanged."""
    codec = MessageCodec()
    line = codec.encode(message)

    assert line.endswith(b"\n") and line.count(b"\n") == 1
    assert codec.decode(line) == message


@pytest.mark.small
def test_the_proposal_line_is_the_documented_one() -> None:
    """Checks the format written in the SESSION design."""
    line = MessageCodec().encode(Proposal(PacketSent(Side.CLIENT, Packet(0, 0, 100, 10)), 0))

    assert line == (
        b'{"format_version":1,"type":"proposal","after_index":0,"event":{"type":"packet",'
        b'"side":"client","packet":{"seq":0,"ack":0,"rwnd":100,"length":10}}}\n'
    )


def _line(body: str) -> bytes:
    """Wraps the fields after the version into one line."""
    return ('{"format_version":1,' + body + "}\n").encode()


def _packet(seq: str) -> bytes:
    """Builds a proposal whose seq is the raw JSON ``seq``."""
    return _line(
        '"type":"proposal","after_index":0,"event":{"type":"packet","side":"client",'
        f'"packet":{{"seq":{seq},"ack":0,"rwnd":1,"length":1}}}}'
    )


@pytest.mark.small
@pytest.mark.parametrize(
    "line",
    [
        b"",
        b"not json\n",
        b"\xff\xfe\n",
        b"[1]\n",
        b'{"format_version":2,"type":"settings","time_limit_seconds":1}\n',
        b'{"format_version":true,"type":"settings","time_limit_seconds":1}\n',
        _line('"type":"nonsense"'),
        _line('"type":["settings"]'),
        _line('"type":"settings"'),
        _line('"type":"settings","time_limit_seconds":1,"extra":1'),
        _line('"type":"settings","time_limit_seconds":0'),
        _line('"type":"settings","time_limit_seconds":NaN'),
        _line('"type":"settings","time_limit_seconds":true'),
        _line('"type":"settings","time_limit_seconds":1e400'),
        _line('"type":"settings","time_limit_seconds":1' + "0" * 400),
        _line('"type":"refusal","after_index":-1,"reason":"x"'),
        _line('"type":"refusal","after_index":0,"reason":"a\\u001bb"'),
        _line('"type":"proposal","after_index":0,"event":{"type":"error","side":"mars"}'),
        _line('"type":"proposal","after_index":0,"event":{"type":"x","side":"client"}'),
        _packet("true"),
        _packet("1.5"),
        _packet('"1"'),
        _packet("99999999999"),
        _packet("9" * 5000),
        b"[" * 30000 + b"\n",
        b" " * K_MAX_LINE_BYTES + b"\n",
    ],
)
def test_a_malformed_line_is_refused(line: bytes) -> None:
    """Checks that nothing but the game's own error leaves the codec."""
    with pytest.raises(TcpGameError):
        MessageCodec().decode(line)


@pytest.mark.small
def test_link_closed_is_never_written() -> None:
    """Checks that a local notice cannot travel."""
    with pytest.raises(TcpGameError):
        MessageCodec().encode(LinkClosed("x"))
