# event_codec.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Translates game events to JSON objects and back."""

from __future__ import annotations

from typing import Any

from tcpgame.game import ErrorDeclared, GameEvent, MatchEnded, PacketSent, ResponseTimedOut
from tcpgame.net.json_fields import read_integer, read_object
from tcpgame.protocol import K_FIELD_LIMIT, Packet, Side, TcpGameError

_PACKET_FIELDS = ("seq", "ack", "rwnd", "length")
_PLAIN_EVENTS: dict[str, type[ErrorDeclared] | type[ResponseTimedOut] | type[MatchEnded]] = {
    "error": ErrorDeclared,
    "timeout": ResponseTimedOut,
    "end": MatchEnded,
}


def encode_event(event: GameEvent) -> dict[str, Any]:
    """Returns the JSON object of ``event``."""
    if isinstance(event, PacketSent):
        packet = {name: getattr(event.packet, name) for name in _PACKET_FIELDS}
        return {"type": "packet", "side": event.side.value, "packet": packet}
    kind = next(name for name, cls in _PLAIN_EVENTS.items() if isinstance(event, cls))
    return {"type": kind, "side": event.side.value}


def decode_event(value: Any) -> GameEvent:
    """Returns the event of the JSON object ``value``.

    Raises:
        TcpGameError: the object is not exactly one known event.
    """
    is_packet = isinstance(value, dict) and value.get("type") == "packet"
    names = {"type", "side", "packet"} if is_packet else {"type", "side"}
    fields = read_object(value, frozenset(names))
    side = _read_side(fields["side"])
    if is_packet:
        return PacketSent(side, _read_packet(fields["packet"]))
    kind = fields["type"]
    if not isinstance(kind, str) or kind not in _PLAIN_EVENTS:
        raise TcpGameError("unknown event type")
    return _PLAIN_EVENTS[kind](side)


def _read_side(value: Any) -> Side:
    """Returns the side named by ``value``."""
    for side in Side:
        if side.value == value:
            return side
    raise TcpGameError("unknown side")


def _read_packet(value: Any) -> Packet:
    """Returns the packet of the JSON object ``value``."""
    fields = read_object(value, frozenset(_PACKET_FIELDS))
    seq, ack, rwnd, length = (
        read_integer(fields[name], -K_FIELD_LIMIT, K_FIELD_LIMIT) for name in _PACKET_FIELDS
    )
    return Packet(seq, ack, rwnd, length)
