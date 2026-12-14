# test_history_analyzer.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Checks Go-Back-N, acknowledgment choices and the window of HistoryConnectionAnalyzer."""

from __future__ import annotations

import pytest

from tcpgame.protocol import (
    HistoryConnectionAnalyzer,
    Packet,
    SendConstraints,
    Side,
    Transmission,
)
from tests.support.lecture_example import K_LECTURE_EXAMPLE

K_A, K_B = Side.CLIENT, Side.SERVER


def _sent(side: Side, seq: int, ack: int, rwnd: int, length: int) -> Transmission:
    """Builds one history entry."""
    return Transmission(side, Packet(seq, ack, rwnd, length))


def _constraints(history: tuple[Transmission, ...], sender: Side) -> SendConstraints:
    """Asks the analyzer under test."""
    return HistoryConnectionAnalyzer().constraints(history, sender)


@pytest.mark.small
@pytest.mark.parametrize("side", list(Side))
def test_constraints_start_at_zero_with_the_full_window(side: Side) -> None:
    """Checks the starting state of both sides."""
    assert _constraints((), side) == SendConstraints(0, (0,), 100, 100, False)


@pytest.mark.small
@pytest.mark.parametrize(("sent", "next_seq"), [(6, 30), (8, 10), (10, 20)])
def test_next_seq_goes_back_exactly_after_the_third_duplicate(sent: int, next_seq: int) -> None:
    """Checks the lecture example after two duplicates, after three, and after resending."""
    assert _constraints(K_LECTURE_EXAMPLE[:sent], K_A).next_seq == next_seq


@pytest.mark.small
def test_next_seq_resends_the_data_of_packets_five_and_seven_after_packet_ten() -> None:
    """Checks that Go-Back-N sends everything after the hole again, one packet per turn."""
    first = (*K_LECTURE_EXAMPLE, _sent(K_A, 20, 40, 100, 10))
    second = (*first, _sent(K_B, 40, 30, 100, 5))

    assert _constraints(K_LECTURE_EXAMPLE, K_A).next_seq == 20
    assert _constraints(second, K_A).next_seq == 30


@pytest.mark.small
def test_next_seq_goes_back_again_after_three_further_duplicates() -> None:
    """Checks that a lost retransmission cannot stall the connection."""
    history = list(K_LECTURE_EXAMPLE[:9])
    for turn in range(3):
        history.append(_sent(K_B, 35 + 5 * turn, 10, 100, 5))
        history.append(_sent(K_A, 20 + 10 * turn, 40 + 5 * turn, 100, 10))
    del history[-1]

    assert _constraints(tuple(history), K_A).next_seq == 10


@pytest.mark.small
def test_repeated_acks_count_only_while_data_is_outstanding() -> None:
    """Checks that window updates with nothing in flight are not duplicate acks."""
    history = (
        _sent(K_A, 0, 0, 100, 10),
        *(_sent(K_B, turn, 10, 100, 1) for turn in range(5)),
        _sent(K_A, 10, 5, 100, 10),
        _sent(K_B, 5, 10, 100, 1),
        _sent(K_B, 6, 10, 100, 1),
    )

    assert _constraints(history, K_A).next_seq == 20
    assert _constraints((*history, _sent(K_B, 7, 10, 100, 1)), K_A).next_seq == 10


@pytest.mark.small
def test_ack_choices_cover_only_in_order_data() -> None:
    """Checks that a side may repeat its ack or advance over data it can accept."""
    history = (_sent(K_A, 0, 0, 100, 20), _sent(K_A, 20, 0, 100, 20), _sent(K_A, 60, 0, 100, 5))

    assert _constraints(history, K_B).ack_choices == (0, 20, 40)


@pytest.mark.small
def test_a_full_window_blocks_the_sender_without_a_probe() -> None:
    """Checks that unacknowledged data fills the window and allows nothing more."""
    history = (_sent(K_B, 0, 0, 10, 5), _sent(K_A, 0, 5, 100, 10))

    constraints = _constraints(history, K_A)

    assert constraints.is_blocked
    assert constraints.max_length == 0


@pytest.mark.small
def test_a_zero_window_allows_a_one_byte_probe() -> None:
    """Checks the zero window probe."""
    constraints = _constraints((_sent(K_B, 0, 0, 0, 5),), K_A)

    assert constraints.is_blocked
    assert constraints.max_length == 1


@pytest.mark.small
@pytest.mark.parametrize("side", list(Side))
def test_two_blocked_sides_may_each_send_one_byte(side: Side) -> None:
    """Checks that the two sides cannot deadlock."""
    history = (_sent(K_A, 0, 0, 5, 5), _sent(K_B, 0, 5, 0, 5), _sent(K_A, 5, 5, 0, 1))

    assert _constraints(history, side).max_length == 1
