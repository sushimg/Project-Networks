# command_parser.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Reads one typed line into a packet or a command."""

from __future__ import annotations

from enum import Enum

from tcpgame.console.input_error import InputError
from tcpgame.protocol import K_FIELD_LIMIT, Packet

K_USAGE = "Type: seq ack rwnd length  (four whole numbers), error, history, help or quit."


class Command(Enum):
    """Names every line that is not a packet."""

    ERROR = "error"
    QUIT = "quit"
    HELP = "help"
    HISTORY = "history"


def parse_line(line: str) -> Packet | Command:
    """Returns the packet or command of ``line``; commas may separate the numbers.

    Raises:
        InputError: the line is neither.
    """
    words = line.replace(",", " ").split()
    if len(words) == 1:
        for command in Command:
            if words[0].lower() == command.value:
                return command
    if len(words) != 4:
        raise InputError(f"I did not understand that. {K_USAGE}")
    try:
        seq, ack, rwnd, length = (int(word) for word in words)
    except ValueError as error:
        raise InputError(f"All four values must be whole numbers. {K_USAGE}") from error
    if any(abs(value) > K_FIELD_LIMIT for value in (seq, ack, rwnd, length)):
        raise InputError(f"A value may not be larger than {K_FIELD_LIMIT}.")
    return Packet(seq, ack, rwnd, length)
