# machine_player.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Plays one side in auto mode."""

from __future__ import annotations

import random
from collections.abc import Callable
from typing import final

from tcpgame.game import ErrorDeclared, GameEvent, PacketSent, PublicState
from tcpgame.players.error_detector import ErrorDetector
from tcpgame.players.packet_source import PacketSource
from tcpgame.players.trap_setter import TrapSetter
from tcpgame.ports import Player
from tcpgame.protocol import ConnectionAnalyzer, PacketValidator, Side

K_TRAP_PROBABILITY = 0.15


@final
class MachinePlayer(Player):
    """Catches every impossible packet, then sends a packet when it is obliged to."""

    def __init__(
        self,
        analyzer: ConnectionAnalyzer,
        validator: PacketValidator,
        generator: random.Random,
        builder: PacketSource,
        sets_traps: bool = True,
    ) -> None:
        """Keeps the protocol checks, the random source, the packet source and the trap switch."""
        self._analyzer = analyzer
        self._random = generator
        self._sets_traps = sets_traps
        self._detector = ErrorDetector(validator)
        self._builder = builder
        self._trap_setter = TrapSetter(generator)

    def request_move(
        self,
        state: PublicState,
        side: Side,
        submit: Callable[[GameEvent], None],
    ) -> None:
        """Submits ERROR or a packet at once, or stays silent when nothing is due."""
        if self._detector.should_declare(state.history, side):
            submit(ErrorDeclared(side))
            return
        if state.obliged is not side:
            return
        constraints = self._analyzer.constraints(state.history, side)
        packet = self._builder.build(constraints)
        if packet is None:
            return
        if self._sets_traps and self._random.random() < K_TRAP_PROBABILITY:
            packet = self._trap_setter.spoil(packet, constraints)
        submit(PacketSent(side, packet))

    def withdraw(self) -> None:
        """Does nothing; moves are submitted at once."""
