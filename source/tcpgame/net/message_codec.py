# message_codec.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Writes link messages as newline-delimited JSON, format version 1."""

from __future__ import annotations

import json
import math
import sys
from typing import Any, final

from tcpgame.net.event_codec import decode_event, encode_event
from tcpgame.net.json_fields import read_integer, read_object, read_text
from tcpgame.net.line_codec import LineCodec
from tcpgame.ports import Commit, LinkClosed, LinkMessage, Proposal, Refusal, Settings
from tcpgame.protocol import TcpGameError

K_FORMAT_VERSION = 1
K_MAX_LINE_BYTES = 64 * 1024
"""Longest line a program reads, newline included."""

_FIELDS = {
    "proposal": frozenset({"format_version", "type", "after_index", "event"}),
    "commit": frozenset({"format_version", "type", "index", "event", "digest"}),
    "refusal": frozenset({"format_version", "type", "after_index", "reason"}),
    "settings": frozenset({"format_version", "type", "time_limit_seconds"}),
}


@final
class MessageCodec(LineCodec):
    """Translates ``LinkMessage`` values and refuses every malformed line."""

    def encode(self, message: LinkMessage) -> bytes:
        """Returns the line of ``message``, newline included.

        Raises:
            TcpGameError: ``message`` is ``LinkClosed``, which is never sent.
        """
        body = {"format_version": K_FORMAT_VERSION, **self._body(message)}
        return (json.dumps(body, separators=(",", ":")) + "\n").encode("utf-8")

    def decode(self, line: bytes) -> LinkMessage:
        """Returns the message of ``line``.

        Raises:
            TcpGameError: the line is too long, not UTF-8 JSON, or not exactly one message.
        """
        if len(line) > K_MAX_LINE_BYTES:
            raise TcpGameError("line too long")
        try:
            value = json.loads(line.decode("utf-8"))
        except (ValueError, RecursionError) as error:
            raise TcpGameError("line is not UTF-8 JSON") from error
        kind = value.get("type") if isinstance(value, dict) else None
        if not isinstance(kind, str) or kind not in _FIELDS:
            raise TcpGameError("unknown message type")
        fields = read_object(value, _FIELDS[kind])
        read_integer(fields["format_version"], K_FORMAT_VERSION, K_FORMAT_VERSION)
        return self._message(kind, fields)

    def _body(self, message: LinkMessage) -> dict[str, Any]:
        """Returns the JSON fields of ``message`` without the version."""
        if isinstance(message, Proposal):
            return {
                "type": "proposal",
                "after_index": message.after_index,
                "event": encode_event(message.event),
            }
        if isinstance(message, Commit):
            return {
                "type": "commit",
                "index": message.index,
                "event": encode_event(message.event),
                "digest": message.digest,
            }
        if isinstance(message, Refusal):
            return {
                "type": "refusal",
                "after_index": message.after_index,
                "reason": message.reason,
            }
        if isinstance(message, Settings):
            return {"type": "settings", "time_limit_seconds": message.time_limit_seconds}
        if isinstance(message, LinkClosed):
            raise TcpGameError("LinkClosed is produced locally and never sent")
        raise TcpGameError(f"unknown message: {message}")

    def _message(self, kind: str, fields: dict[str, Any]) -> LinkMessage:
        """Builds the message of type ``kind`` from its checked field names."""
        if kind == "proposal":
            after_index = read_integer(fields["after_index"], 0, sys.maxsize)
            return Proposal(decode_event(fields["event"]), after_index)
        if kind == "commit":
            index = read_integer(fields["index"], 1, sys.maxsize)
            return Commit(index, decode_event(fields["event"]), read_text(fields["digest"]))
        if kind == "refusal":
            after_index = read_integer(fields["after_index"], 0, sys.maxsize)
            return Refusal(after_index, read_text(fields["reason"]))
        seconds = fields["time_limit_seconds"]
        if type(seconds) not in (int, float) or not (math.isfinite(seconds) and seconds > 0):
            raise TcpGameError("the time limit is a positive number")
        return Settings(seconds)
