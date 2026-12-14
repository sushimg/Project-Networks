# __init__.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Holds the human player and the text screen."""

from __future__ import annotations

from tcpgame.console.command_parser import K_USAGE, Command, parse_line
from tcpgame.console.human_player import HumanPlayer
from tcpgame.console.input_error import InputError
from tcpgame.console.line_reader import LineReader
from tcpgame.console.match_log import MatchLog
from tcpgame.console.record_formatter import RecordFormatter
from tcpgame.console.screen import Screen

__all__ = [
    "K_USAGE",
    "Command",
    "HumanPlayer",
    "InputError",
    "LineReader",
    "MatchLog",
    "RecordFormatter",
    "Screen",
    "parse_line",
]
