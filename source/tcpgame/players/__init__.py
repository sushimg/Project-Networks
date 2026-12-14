# __init__.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Holds the machine player."""

from __future__ import annotations

from tcpgame.players.error_detector import ErrorDetector
from tcpgame.players.machine_player import MachinePlayer
from tcpgame.players.packet_builder import PacketBuilder
from tcpgame.players.trap_setter import TrapSetter

__all__ = ["ErrorDetector", "MachinePlayer", "PacketBuilder", "TrapSetter"]
