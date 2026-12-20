# test_demo_machine.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Plays the demo machine (`--max-length`) against typed handouts written from the assignment."""

from __future__ import annotations

import random

import pytest

from tcpgame.game import ErrorDeclared, PacketSent, Score
from tcpgame.players import CappedPacketBuilder, MachinePlayer
from tcpgame.protocol import HistoryConnectionAnalyzer, Packet, RuleBasedValidator, Side
from tests.support.match_table import MatchTable

K_ANALYZER = HistoryConnectionAnalyzer()


def _table(longest: int) -> MatchTable:
    """Seats the demo machine as the server and the test as the human client."""
    machine = MachinePlayer(
        K_ANALYZER,
        RuleBasedValidator(K_ANALYZER),
        random.Random(0),
        CappedPacketBuilder(longest),
        sets_traps=False,
    )
    return MatchTable(server_player=machine)


def _type(table: MatchTable, *lines: tuple[int, int, int, int]) -> None:
    """Types each line as the human client."""
    for seq, ack, rwnd, length in lines:
        table.play(PacketSent(Side.CLIENT, Packet(seq, ack, rwnd, length)))


def _machine_packets(table: MatchTable) -> list[tuple[int, int, int, int]]:
    """Returns the machine's packets in force as four numbers each."""
    return [
        (item.packet.seq, item.packet.ack, item.packet.rwnd, item.packet.length)
        for item in table.public.history
        if item.sender is Side.SERVER
    ]


@pytest.mark.small
def test_demo_machine_answers_a_normal_exchange_with_its_longest_length_and_rwnd_100() -> None:
    """Checks case 1: it acks every byte in order, keeps rwnd 100 and sends 10 bytes."""
    table = _table(10)

    _type(table, (0, 0, 100, 10), (10, 10, 90, 10), (20, 20, 80, 10))

    assert _machine_packets(table) == [(0, 10, 100, 10), (10, 20, 100, 10), (20, 30, 100, 10)]
    assert table.public.score == Score()


@pytest.mark.small
def test_demo_machine_goes_back_exactly_after_the_third_duplicate_ack() -> None:
    """Checks cases 2 and 3: new data after two repeats, byte 0 after the third, then in order."""
    table = _table(10)

    _type(table, (0, 0, 100, 10), (10, 0, 100, 10), (20, 0, 100, 10))
    assert _machine_packets(table)[-1] == (20, 30, 100, 10)

    _type(table, (30, 0, 100, 10))
    assert _machine_packets(table)[-1] == (0, 40, 100, 10)

    _type(table, (40, 10, 100, 10), (50, 20, 100, 10))
    assert _machine_packets(table)[-2:] == [(10, 50, 100, 10), (20, 60, 100, 10)]
    assert table.public.score == Score()


@pytest.mark.small
def test_demo_machine_fits_its_packet_into_the_free_window() -> None:
    """Checks case 4: with 5 bytes of window left, it sends 5 although 10 are allowed."""
    table = _table(10)
    _type(table, (0, 0, 100, 10))
    _type(table, *((10 * k, 10 * k, 100 - 10 * k, 10) for k in range(1, 10)))
    assert _machine_packets(table)[-1] == (90, 100, 100, 10)

    _type(table, (100, 100, 5, 10))

    assert _machine_packets(table)[-1] == (100, 110, 100, 5)


@pytest.mark.small
def test_demo_machine_sends_nothing_in_a_closed_window_and_the_closer_pays() -> None:
    """Checks case 4: after rwnd 0 the machine is silent and the human loses the point."""
    table = _table(10)
    _type(table, (0, 0, 100, 10))
    _type(table, *((10 * k, 10 * k, 100 - 10 * k, 10) for k in range(1, 10)))
    sent = len(_machine_packets(table))

    _type(table, (100, 100, 0, 10))
    table.wait(60)

    assert len(_machine_packets(table)) == sent
    assert table.public.score == Score(client=-1)

    _type(table, (110, 100, 100, 10))
    assert _machine_packets(table)[-1] == (100, 120, 100, 10)


@pytest.mark.small
def test_demo_machine_catches_an_impossible_packet_and_punishes_a_wrong_error() -> None:
    """Checks case 5: ERROR for the jump in seq, then the human's own wrong ERROR."""
    table = _table(10)
    _type(table, (0, 0, 100, 10))

    _type(table, (999, 10, 100, 10))
    assert table.public.score == Score(server=1)

    _type(table, (10, 10, 100, 10))
    table.play(ErrorDeclared(Side.CLIENT))

    assert table.public.score == Score(server=1, client=-1)
