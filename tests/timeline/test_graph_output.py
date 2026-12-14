# test_graph_output.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Checks that the graph is written as a picture, however long the match is."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest

from tcpgame.game import PacketSent
from tcpgame.protocol import Packet, Side
from tcpgame.timeline import GraphRenderer, GraphWriter, Timeline, build_timeline
from tests.support.lecture_example import K_LECTURE_EXAMPLE
from tests.support.match_table import MatchTable

K_PNG = b"\x89PNG\r\n\x1a\n"


def _lecture_table() -> MatchTable:
    """Plays the lecture example."""
    table = MatchTable()
    for item in K_LECTURE_EXAMPLE:
        table.play(PacketSent(item.sender, item.packet))
    return table


@pytest.mark.medium
def test_the_writer_leaves_one_picture_and_no_temporary_file(tmp_path: Path) -> None:
    """Checks the graph after a whole match."""
    writer = GraphWriter(tmp_path / "out" / "game.png", GraphRenderer())
    for record in _lecture_table().records[Side.SERVER].records:
        writer.on_record(record)
    writer.close()
    writer.close()

    assert [path.name for path in (tmp_path / "out").iterdir()] == ["game.png"]
    assert (tmp_path / "out" / "game.png").read_bytes().startswith(K_PNG)


@pytest.mark.medium
def test_a_very_long_match_still_fits_in_one_picture(tmp_path: Path) -> None:
    """Checks a thousand rows."""
    arrow = build_timeline(_lecture_table().records[Side.SERVER].records).arrows[0]
    timeline = Timeline(tuple(replace(arrow, row=row) for row in range(1000)))

    GraphRenderer().save(timeline, tmp_path / "long.png")

    assert (tmp_path / "long.png").read_bytes().startswith(K_PNG)


@pytest.mark.medium
def test_an_unwritable_graph_is_only_warned_about(tmp_path: Path) -> None:
    """Checks that a directory in place of the file does not stop the thread."""
    table = MatchTable()
    table.play(PacketSent(Side.CLIENT, Packet(0, 0, 100, 10)))
    writer = GraphWriter(tmp_path, GraphRenderer())

    writer.on_record(table.records[Side.SERVER].records[0])
    writer.close()

    assert tmp_path.is_dir()
