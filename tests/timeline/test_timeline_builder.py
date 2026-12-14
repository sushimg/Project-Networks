# test_timeline_builder.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Checks the layout of the timeline."""

from __future__ import annotations

import pytest

from tcpgame.game import ErrorDeclared, PacketSent, Score
from tcpgame.protocol import Packet, Side
from tcpgame.timeline import ArrowKind, build_timeline
from tests.support.lecture_example import K_LECTURE_EXAMPLE
from tests.support.match_table import MatchTable


@pytest.mark.small
def test_the_lecture_example_shows_its_retransmission_and_duplicate_acks() -> None:
    """Checks packet 9 as resent and packets 4, 6 and 8 as duplicate acks."""
    table = MatchTable()
    for item in K_LECTURE_EXAMPLE:
        table.play(PacketSent(item.sender, item.packet))

    arrows = build_timeline(table.records[Side.SERVER].records).arrows

    assert [index for index, arrow in enumerate(arrows, 1) if arrow.is_retransmission] == [9]
    assert [index for index, arrow in enumerate(arrows, 1) if arrow.is_duplicate_ack] == [4, 6, 8]
    assert not any(arrow.is_cancelled for arrow in arrows)


@pytest.mark.small
def test_a_ruling_greys_the_cancelled_packets_and_writes_the_score() -> None:
    """Checks Scenario 3: everything from the impossible packet on is cancelled."""
    table = MatchTable()
    table.play(PacketSent(Side.CLIENT, Packet(0, 0, 100, 10)))
    table.play(PacketSent(Side.SERVER, Packet(7, 10, 100, 20)))
    table.play(PacketSent(Side.CLIENT, Packet(10, 0, 100, 10)))
    table.play(PacketSent(Side.SERVER, Packet(27, 10, 100, 5)))

    timeline = build_timeline(table.records[Side.CLIENT].records)

    assert [arrow.is_cancelled for arrow in timeline.arrows] == [False, True, True, True]
    assert timeline.score == Score(-1, -1)
    assert [note.row for note in timeline.notes] == [3]
    assert "nobody noticed: server -1, client -1" in timeline.notes[0].text


@pytest.mark.small
def test_an_error_has_its_own_row() -> None:
    """Checks the mark of a wrong ERROR."""
    table = MatchTable()
    table.play(ErrorDeclared(Side.CLIENT))

    timeline = build_timeline(table.records[Side.CLIENT].records)

    assert [arrow.kind for arrow in timeline.arrows] == [ArrowKind.ERROR]
    assert "wrong ERROR: client -1" in timeline.notes[0].text
