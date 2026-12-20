# test_capped_packet_builder.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Checks the machine's demo rules: longest length, free window, rwnd 100, silence at 0."""

from __future__ import annotations

import pytest

from tcpgame.players import CappedPacketBuilder
from tcpgame.protocol import (
    HistoryConnectionAnalyzer,
    Packet,
    RuleBasedValidator,
    Side,
    Transmission,
)

K_ANALYZER = HistoryConnectionAnalyzer()
K_VALIDATOR = RuleBasedValidator(K_ANALYZER)


def _answer(longest: int, *packets: Packet) -> Packet | None:
    """Returns the server's packet after the client sent ``packets`` alone in turn."""
    history: list[Transmission] = []
    for packet in packets:
        history.append(Transmission(Side.CLIENT, packet))
    return CappedPacketBuilder(longest).build(K_ANALYZER.constraints(history, Side.SERVER))


@pytest.mark.small
@pytest.mark.parametrize(
    ("longest", "client", "expected"),
    [
        (10, Packet(0, 0, 100, 10), Packet(0, 10, 100, 10)),
        (30, Packet(0, 0, 100, 10), Packet(0, 10, 100, 30)),
        (500, Packet(0, 0, 100, 10), Packet(0, 10, 100, 100)),
        (10, Packet(0, 0, 4, 4), Packet(0, 4, 100, 4)),
        (10, Packet(0, 0, 3, 3), Packet(0, 3, 100, 3)),
        (10, Packet(0, 0, 100, 1), Packet(0, 1, 100, 10)),
    ],
)
def test_the_machine_sends_the_smaller_of_the_longest_length_and_the_free_window(
    longest: int, client: Packet, expected: Packet
) -> None:
    """Checks length, ack and the window that stays at 100."""
    assert _answer(longest, client) == expected


@pytest.mark.small
def test_the_machine_stays_silent_while_the_window_is_zero() -> None:
    """Checks that a closed window gives no packet, not even a probe."""
    assert _answer(10, Packet(0, 0, 0, 10)) is None


@pytest.mark.small
def test_the_machine_goes_back_after_three_duplicate_acks() -> None:
    """Checks Go-Back-N: the fourth identical ack sends the machine back to that byte."""
    history = [
        Transmission(Side.CLIENT, Packet(0, 0, 100, 10)),
        Transmission(Side.SERVER, Packet(0, 10, 100, 10)),
        Transmission(Side.CLIENT, Packet(10, 0, 100, 10)),
        Transmission(Side.SERVER, Packet(10, 20, 100, 10)),
        Transmission(Side.CLIENT, Packet(20, 0, 100, 10)),
        Transmission(Side.SERVER, Packet(20, 30, 100, 10)),
        Transmission(Side.CLIENT, Packet(30, 0, 100, 10)),
    ]

    packet = CappedPacketBuilder(10).build(K_ANALYZER.constraints(history, Side.SERVER))

    assert packet == Packet(0, 40, 100, 10)


@pytest.mark.small
def test_the_machines_packets_pass_the_validator() -> None:
    """Checks the oracle of the rules: the validator, which the builder does not use."""
    history = [Transmission(Side.CLIENT, Packet(0, 0, 100, 10))]
    packet = CappedPacketBuilder(7).build(K_ANALYZER.constraints(history, Side.SERVER))
    assert packet is not None

    assert not K_VALIDATOR.violations(history, Transmission(Side.SERVER, packet))


@pytest.mark.small
def test_a_longest_length_below_one_is_refused() -> None:
    """Checks the constructor."""
    with pytest.raises(ValueError, match="at least 1"):
        CappedPacketBuilder(0)
