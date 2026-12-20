# test_auto_mode_cases.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Plays the graded cases against the machine with both switches off, as in the demo."""

from __future__ import annotations

import random

import pytest

from tcpgame.game import ErrorDeclared, PacketSent, RulingKind, Score
from tcpgame.players import MachinePlayer, PacketBuilder
from tcpgame.protocol import (
    HistoryConnectionAnalyzer,
    Packet,
    RuleBasedValidator,
    SendConstraints,
    Side,
)
from tests.support.match_table import MatchTable

K_ANALYZER = HistoryConnectionAnalyzer()


def _table() -> MatchTable:
    """Seats the machine as the server and the test as the human client."""
    generator = random.Random(11)
    machine = MachinePlayer(
        K_ANALYZER,
        RuleBasedValidator(K_ANALYZER),
        generator,
        PacketBuilder(generator, pretends=False),
        sets_traps=False,
    )
    return MatchTable(server_player=machine)


def _mine(table: MatchTable) -> SendConstraints:
    """Returns what the human client may send."""
    return K_ANALYZER.constraints(table.public.history, Side.CLIENT)


def _send(table: MatchTable, seq: int, ack: int, rwnd: int, length: int) -> None:
    """Types one packet as the human."""
    table.play(PacketSent(Side.CLIENT, Packet(seq, ack, rwnd, length)))


def _send_honestly(table: MatchTable, length: int = 10) -> None:
    """Types a packet that acknowledges everything."""
    mine = _mine(table)
    _send(table, mine.next_seq, mine.ack_choices[-1], 100, length)


def _machine_packets(table: MatchTable) -> list[Packet]:
    """Returns the machine's packets in force."""
    return [item.packet for item in table.public.history if item.sender is Side.SERVER]


def _rulings(table: MatchTable) -> list[RulingKind]:
    """Returns every ruling of the match."""
    return [
        ruling.kind for record in table.records[Side.CLIENT].records for ruling in record.rulings
    ]


@pytest.mark.small
def test_case_1_the_machine_answers_every_packet_validly() -> None:
    """Checks ten turns without any ruling."""
    table = _table()
    for _ in range(10):
        _send_honestly(table)

    assert len(table.public.history) == 20
    assert table.server.state.suspect_index is None
    assert _rulings(table) == []


@pytest.mark.small
def test_cases_2_and_3_the_machine_goes_back_after_exactly_three_duplicates() -> None:
    """Checks that the machine resends from the missing byte after the third repeat."""
    table = _table()
    _send_honestly(table)
    missing = _mine(table).ack_choices[0]
    seen: list[list[int]] = []
    for _ in range(3):
        mine = _mine(table)
        _send(table, mine.next_seq, missing, 100, 10)
        seen.append([packet.seq for packet in _machine_packets(table)])
    packets = _machine_packets(table)

    # Two duplicates: only new data. The third: back to the missing byte.
    assert seen[1] == sorted(set(seen[1]))
    assert seen[1][-1] > missing
    assert packets[-1].seq == missing

    mine = _mine(table)
    _send(table, mine.next_seq, mine.ack_choices[-1], 100, 10)
    after = _machine_packets(table)[-1]
    assert after.seq == packets[-1].seq + packets[-1].length
    assert table.server.state.suspect_index is None


@pytest.mark.small
def test_case_4_the_machine_respects_a_closed_window_and_waits() -> None:
    """Checks that a zero window silences the machine and obliges the human."""
    table = _table()
    for _ in range(40):
        mine = _mine(table)
        ack = mine.ack_choices[-1]
        _send(table, mine.next_seq, ack, mine.min_rwnd(ack), 10)
        if table.public.history[-1].packet.rwnd == 0:
            break
    sent_before = len(_machine_packets(table))

    assert table.public.history[-1].sender is Side.CLIENT
    assert table.public.history[-1].packet.rwnd == 0
    assert table.public.obliged is Side.CLIENT

    table.wait(60)
    assert table.public.score == Score(client=-1)
    assert len(_machine_packets(table)) == sent_before

    _send_honestly(table, 1)
    assert len(_machine_packets(table)) == sent_before + 1
    assert table.server.state.suspect_index is None


@pytest.mark.small
def test_case_5_the_machine_catches_an_impossible_packet_and_a_wrong_error_costs() -> None:
    """Checks one point to the machine and one lost by the human."""
    table = _table()
    _send_honestly(table)
    mine = _mine(table)
    _send(table, mine.next_seq + 7, mine.ack_choices[-1], 100, 10)

    assert _rulings(table) == [RulingKind.ERROR_CAUGHT]
    assert table.public.score == Score(server=1)
    assert table.public.obliged is Side.CLIENT

    _send_honestly(table)
    table.play(ErrorDeclared(Side.CLIENT))

    assert _rulings(table)[-1] is RulingKind.WRONG_ERROR
    assert table.public.score == Score(server=1, client=-1)
