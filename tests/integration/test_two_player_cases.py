# test_two_player_cases.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Plays the six graded cases in two-player mode with the numbers of the project document."""

from __future__ import annotations

import pytest

from tcpgame.game import ErrorDeclared, PacketSent, RulingKind, Score
from tcpgame.protocol import Packet, Side, Transmission
from tests.support.lecture_example import K_LECTURE_EXAMPLE
from tests.support.match_table import MatchTable

K_A, K_B = Side.CLIENT, Side.SERVER


def _send(table: MatchTable, side: Side, seq: int, ack: int, rwnd: int, length: int) -> None:
    """Types one packet."""
    table.play(PacketSent(side, Packet(seq, ack, rwnd, length)))


def _play(table: MatchTable, packets: tuple[Transmission, ...]) -> None:
    """Types the packets in order."""
    for item in packets:
        table.play(PacketSent(item.sender, item.packet))


def _kinds(table: MatchTable) -> list[RulingKind]:
    """Returns every ruling of the match."""
    return [ruling.kind for record in table.records[K_A].records for ruling in record.rulings]


@pytest.mark.small
def test_case_1_normal_data_exchange_scores_nothing() -> None:
    """Checks three valid packets."""
    table = MatchTable()
    _play(table, K_LECTURE_EXAMPLE[:3])

    assert table.public.history == K_LECTURE_EXAMPLE[:3]
    assert table.public.score == Score()
    assert table.server.state.suspect_index is None


@pytest.mark.small
def test_cases_2_and_3_duplicate_acks_then_go_back_n_are_all_accepted() -> None:
    """Checks the whole example, then the resending of packets 5 and 7."""
    table = MatchTable()
    _play(table, K_LECTURE_EXAMPLE)
    _send(table, K_A, 20, 40, 100, 10)
    _send(table, K_B, 40, 30, 100, 5)
    _send(table, K_A, 30, 45, 100, 10)

    assert len(table.public.history) == 13
    assert table.server.state.suspect_index is None
    assert table.public.score == Score()


@pytest.mark.small
@pytest.mark.parametrize("sent", [6, 8])
def test_case_2_retransmission_two_duplicates_early_is_an_error(sent: int) -> None:
    """Checks that going back is caught before the third duplicate and accepted after it."""
    table = MatchTable()
    _play(table, K_LECTURE_EXAMPLE[:sent])
    _send(table, K_A, 10, 30 if sent == 6 else 35, 100, 10)
    table.play(ErrorDeclared(K_B))

    expected = RulingKind.ERROR_CAUGHT if sent == 6 else RulingKind.WRONG_ERROR
    assert _kinds(table) == [expected]


@pytest.mark.small
def test_case_4_a_closed_window_obliges_and_penalizes_its_closer() -> None:
    """Checks rwnd 0: the closer times out, a probe is legal, the window reopens."""
    table = MatchTable()
    _send(table, K_A, 0, 0, 100, 100)
    _send(table, K_B, 0, 100, 0, 5)

    assert table.public.obliged is K_B
    assert table.public.may_act == frozenset(Side)

    table.wait(60)
    assert table.public.score == Score(server=-1)
    _send(table, K_A, 100, 5, 100, 1)
    assert table.public.obliged is K_B
    _send(table, K_B, 5, 101, 40, 5)
    _send(table, K_A, 101, 10, 100, 40)

    assert table.server.state.suspect_index is None
    assert table.public.score == Score(server=-1)


@pytest.mark.small
def test_case_4_more_data_than_the_window_is_an_error() -> None:
    """Checks that the other side must respect a small window."""
    table = MatchTable()
    _send(table, K_A, 0, 0, 100, 90)
    _send(table, K_B, 0, 90, 10, 5)
    _send(table, K_A, 90, 5, 100, 11)
    table.play(ErrorDeclared(K_B))

    assert _kinds(table) == [RulingKind.ERROR_CAUGHT]


@pytest.mark.small
def test_case_5_scenario_1_and_a_wrong_error() -> None:
    """Checks the numbers of the slides: window 50 after 20 received bytes."""
    table = MatchTable()
    _play(table, K_LECTURE_EXAMPLE[:2])
    _send(table, K_A, 10, 20, 50, 10)
    table.play(ErrorDeclared(K_B))

    assert table.public.history == K_LECTURE_EXAMPLE[:2]
    assert table.public.score == Score(server=1)
    assert table.public.obliged is K_A

    _send(table, K_A, 10, 20, 80, 10)
    table.play(ErrorDeclared(K_B))

    assert table.public.score == Score(server=0)
    assert table.public.obliged is K_B
    assert len(table.public.history) == 3


@pytest.mark.small
def test_case_6_scenario_2_the_sender_reports_its_own_packet() -> None:
    """Checks the point and the cancellation."""
    table = MatchTable()
    _play(table, K_LECTURE_EXAMPLE[:2])
    _send(table, K_A, 99, 20, 100, 10)
    _send(table, K_B, 20, 10, 100, 5)
    table.play(ErrorDeclared(K_A))

    assert _kinds(table) == [RulingKind.ERROR_REPORTED]
    assert table.public.history == K_LECTURE_EXAMPLE[:2]
    assert table.public.score == Score(client=1)
    assert table.public.obliged is K_A


@pytest.mark.small
def test_case_6_scenario_3_nobody_notices() -> None:
    """Checks that both lose a point and the game resumes from the last valid state."""
    table = MatchTable()
    _play(table, K_LECTURE_EXAMPLE[:2])
    _send(table, K_A, 99, 20, 100, 10)
    _send(table, K_B, 20, 10, 100, 5)
    _send(table, K_A, 109, 25, 100, 10)

    assert _kinds(table) == [RulingKind.ERROR_UNNOTICED]
    assert table.public.history == K_LECTURE_EXAMPLE[:2]
    assert table.public.score == Score(-1, -1)

    _play(table, K_LECTURE_EXAMPLE[2:3])
    assert table.server.state.suspect_index is None
