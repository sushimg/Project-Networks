# json_fields.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Reads the typed fields of a decoded JSON object, refusing anything unexpected."""

from __future__ import annotations

from typing import Any

from tcpgame.protocol import TcpGameError


def read_object(value: Any, names: frozenset[str]) -> dict[str, Any]:
    """Returns ``value`` when it is an object with exactly the fields ``names``.

    Raises:
        TcpGameError: it is not an object, or a field is missing or unknown.
    """
    if not isinstance(value, dict):
        raise TcpGameError("expected a JSON object")
    if value.keys() != names:
        missing = sorted(names - value.keys())
        unknown = sorted(value.keys() - names)
        raise TcpGameError(f"wrong fields: missing {missing}, unknown {len(unknown)}")
    return value


def read_integer(value: Any, low: int, high: int) -> int:
    """Returns ``value`` when it is an integer from ``low`` to ``high``; a boolean is not.

    Raises:
        TcpGameError: it is not such an integer.
    """
    if type(value) is not int or not low <= value <= high:
        raise TcpGameError(f"expected an integer from {low} to {high}")
    return value


def read_text(value: Any) -> str:
    """Returns ``value`` when it is printable text.

    Raises:
        TcpGameError: it is not a string, or holds control characters.
    """
    if not isinstance(value, str) or not value.isprintable():
        raise TcpGameError("expected printable text")
    return value
