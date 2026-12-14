# input_error.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares a line a player typed that the console cannot read."""

from __future__ import annotations

from typing import final

from tcpgame.protocol import TcpGameError


@final
class InputError(TcpGameError):
    """Says what is wrong with one typed line."""
