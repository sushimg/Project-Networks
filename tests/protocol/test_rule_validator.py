# test_rule_validator.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Checks each validity rule just inside and just outside its limit."""

from __future__ import annotations

import pytest

from tcpgame.protocol import (
    HistoryConnectionAnalyzer,
    Packet,
    RuleBasedValidator,
    Side,
    Transmission,
)
from tests.support.lecture_example import K_LECTURE_EXAMPLE

K_A, K_B = Side.CLIENT, Side.SERVER
# B has received 0..10 from A and A has received 0..20 from B.
K_HISTORY = K_LECTURE_EXAMPLE[:2]


def _broken(history: tuple[Transmission, ...], side: Side, packet: Packet) -> list[str]:
    """Returns the ids of the rules the packet breaks."""
    validator = RuleBasedValidator(HistoryConnectionAnalyzer())
    return [item.rule_id for item in validator.violations(history, Transmission(side, packet))]


@pytest.mark.small
def test_the_lecture_example_has_no_violation() -> None:
    """Checks every packet of the project document against the ones before it."""
    found = [
        _broken(K_LECTURE_EXAMPLE[:index], item.sender, item.packet)
        for index, item in enumerate(K_LECTURE_EXAMPLE)
    ]

    assert found == [[]] * len(K_LECTURE_EXAMPLE)


@pytest.mark.small
@pytest.mark.parametrize(
    ("packet", "rules"),
    [
        (Packet(10, 20, 100, 1), []),
        (Packet(10, 20, 100, 0), ["LEN-1"]),
        (Packet(10, 20, 100, -4), ["LEN-1"]),
        (Packet(10, 20, 100, 100), []),
        (Packet(10, 20, 100, 101), ["LEN-2"]),
        (Packet(9, 20, 100, 10), ["SEQ-1"]),
        (Packet(11, 20, 100, 10), ["SEQ-1"]),
        (Packet(10, 0, 100, 10), []),
        (Packet(10, 19, 100, 10), ["ACK-1"]),
        (Packet(10, 21, 100, 10), ["ACK-1"]),
        (Packet(10, 20, 80, 10), []),
        (Packet(10, 20, 79, 10), ["WND-1"]),
        (Packet(10, 20, 5000, 10), []),
    ],
)
def test_each_rule_has_an_exact_limit(packet: Packet, rules: list[str]) -> None:
    """Checks the third packet of the slides at and beyond every limit."""
    assert _broken(K_HISTORY, K_A, packet) == rules


@pytest.mark.small
def test_every_broken_rule_is_reported() -> None:
    """Checks that the report does not stop at the first violation."""
    assert _broken((), K_A, Packet(7, 7, -1, 0)) == ["LEN-1", "SEQ-1", "ACK-1", "WND-1"]


@pytest.mark.small
def test_the_window_may_not_shrink_for_data_that_was_not_acknowledged() -> None:
    """Checks that pretending a loss gives no right to close the window."""
    history = (
        Transmission(K_A, Packet(0, 0, 100, 20)),
        Transmission(K_B, Packet(0, 0, 100, 5)),
        Transmission(K_A, Packet(20, 0, 100, 20)),
    )

    assert _broken(history, K_B, Packet(5, 0, 99, 5)) == ["WND-1"]


@pytest.mark.small
@pytest.mark.parametrize(("sent", "rules"), [(6, ["SEQ-1"]), (8, [])])
def test_retransmission_is_possible_only_after_the_third_duplicate(
    sent: int, rules: list[str]
) -> None:
    """Checks that going back after two duplicates is impossible."""
    assert _broken(K_LECTURE_EXAMPLE[:sent], K_A, Packet(10, 30, 100, 10)) == rules


@pytest.mark.small
def test_new_data_after_the_third_duplicate_is_impossible() -> None:
    """Checks that the sender must go back."""
    assert _broken(K_LECTURE_EXAMPLE[:8], K_A, Packet(40, 35, 100, 10)) == ["SEQ-1"]
