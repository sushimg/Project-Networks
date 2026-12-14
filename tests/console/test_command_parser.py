# test_command_parser.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Checks what a typed line means."""

from __future__ import annotations

import pytest

from tcpgame.console import Command, InputError, parse_line
from tcpgame.protocol import Packet


@pytest.mark.small
@pytest.mark.parametrize(
    ("line", "expected"),
    [
        ("0 0 100 10", Packet(0, 0, 100, 10)),
        ("  10   20 50 10  ", Packet(10, 20, 50, 10)),
        ("10,20,50,10", Packet(10, 20, 50, 10)),
        ("-1 0 0 0", Packet(-1, 0, 0, 0)),
        ("error", Command.ERROR),
        ("ERROR", Command.ERROR),
        ("quit", Command.QUIT),
        ("help", Command.HELP),
        ("history", Command.HISTORY),
    ],
)
def test_a_good_line_is_read(line: str, expected: Packet | Command) -> None:
    """Checks each accepted form."""
    assert parse_line(line) == expected


@pytest.mark.small
@pytest.mark.parametrize(
    "line",
    ["", "1 2 3", "1 2 3 4 5", "a b c d", "1.5 0 0 1", "errors", "9999999999 0 0 1", "9" * 5000],
)
def test_a_bad_line_is_explained(line: str) -> None:
    """Checks that only the console's own error comes out."""
    with pytest.raises(InputError):
        parse_line(line)
