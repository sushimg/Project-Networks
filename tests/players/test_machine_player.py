# test_machine_player.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Checks the machine player against the real protocol rules."""

from __future__ import annotations

import random

import pytest

from tcpgame.game import ErrorDeclared, GameEvent, MatchState, PacketSent
from tcpgame.players import MachinePlayer, PacketBuilder, TrapSetter
from tcpgame.protocol import (
    HistoryConnectionAnalyzer,
    Packet,
    RuleBasedValidator,
    Side,
    Transmission,
)
from tests.support.match_table import real_referee

K_ANALYZER = HistoryConnectionAnalyzer()
K_VALIDATOR = RuleBasedValidator(K_ANALYZER)


def _machine(seed: int, sets_traps: bool, pretends: bool) -> MachinePlayer:
    """Builds a machine with a fixed seed."""
    generator = random.Random(seed)
    return MachinePlayer(
        K_ANALYZER, K_VALIDATOR, generator, PacketBuilder(generator, pretends), sets_traps
    )


def _play(turns: int, seed: int, sets_traps: bool, pretends: bool) -> list[GameEvent]:
    """Lets two machines play; returns the events. Every turn must produce one."""
    referee = real_referee()
    machines = {
        side: _machine(seed + index, sets_traps, pretends) for index, side in enumerate(Side)
    }
    state: MatchState = referee.initial_state()
    events: list[GameEvent] = []
    for _ in range(turns):
        side = state.public.obliged
        chosen: list[GameEvent] = []
        machines[side].request_move(state.public, side, chosen.append)
        assert referee.permits(state, chosen[0])
        state = referee.apply(state, chosen[0]).state
        events.append(chosen[0])
    return events


@pytest.mark.medium
def test_with_both_switches_off_a_thousand_turns_are_all_possible() -> None:
    """Checks that the demo setting never errs and never declares ERROR."""
    events = _play(1000, seed=1, sets_traps=False, pretends=False)

    referee = real_referee()
    state = referee.initial_state()
    for event in events:
        assert isinstance(event, PacketSent)
        state = referee.apply(state, event).state
        assert state.suspect_index is None


@pytest.mark.medium
@pytest.mark.parametrize("seed", range(5))
def test_two_machines_with_traps_and_pretending_never_stall(seed: int) -> None:
    """Checks that there is always a next move, and that traps are always caught."""
    events = _play(300, seed=seed, sets_traps=True, pretends=True)

    assert any(isinstance(event, ErrorDeclared) for event in events)


@pytest.mark.small
def test_the_same_seed_gives_the_same_moves() -> None:
    """Checks that a match can be reproduced."""
    assert _play(30, 7, True, True) == _play(30, 7, True, True)


@pytest.mark.small
def test_every_trap_breaks_a_rule() -> None:
    """Checks 500 traps built on a history with a window that is partly used."""
    history = (
        Transmission(Side.CLIENT, Packet(0, 0, 100, 10)),
        Transmission(Side.SERVER, Packet(0, 10, 100, 20)),
    )
    constraints = K_ANALYZER.constraints(history, Side.CLIENT)
    builder = PacketBuilder(random.Random(3), pretends=True)
    trap_setter = TrapSetter(random.Random(4))

    spoiled = [trap_setter.spoil(builder.build(constraints), constraints) for _ in range(500)]

    assert all(
        K_VALIDATOR.violations(history, Transmission(Side.CLIENT, packet)) for packet in spoiled
    )


@pytest.mark.small
def test_the_machine_reports_its_own_missed_trap_only_after_a_reply() -> None:
    """Checks Scenario 2 from the sender's side."""
    trap = Transmission(Side.SERVER, Packet(5, 0, 100, 5))
    reply = Transmission(Side.CLIENT, Packet(10, 0, 100, 5))
    first = Transmission(Side.CLIENT, Packet(0, 0, 100, 10))
    referee = real_referee()
    state = referee.apply(referee.initial_state(), PacketSent(first.sender, first.packet)).state
    state = referee.apply(state, PacketSent(trap.sender, trap.packet)).state
    state = referee.apply(state, PacketSent(reply.sender, reply.packet)).state
    chosen: list[GameEvent] = []

    _machine(0, False, False).request_move(state.public, Side.SERVER, chosen.append)

    assert chosen == [ErrorDeclared(Side.SERVER)]
