# test_console.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Checks the human player, the screen, the reader and the log."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from tcpgame.console import HumanPlayer, LineReader, MatchLog, RecordFormatter, Screen
from tcpgame.game import ErrorDeclared, GameEvent, PacketSent, PublicState, Score
from tcpgame.protocol import HistoryConnectionAnalyzer, Packet, RuleBasedValidator, Side
from tests.support.match_table import MatchTable

K_FORMATTER = RecordFormatter(RuleBasedValidator(HistoryConnectionAnalyzer()))
K_STATE = PublicState((), Score(), Side.CLIENT, frozenset({Side.CLIENT}))


def _player() -> tuple[HumanPlayer, list[str], list[str]]:
    """Returns a player with what it wrote and how often it quit."""
    written: list[str] = []
    quits: list[str] = []
    return HumanPlayer(written.append, K_FORMATTER, lambda: quits.append("quit")), written, quits


@pytest.mark.small
def test_a_typed_packet_answers_the_request_once() -> None:
    """Checks that a second line is ignored until the next request."""
    player, written, _ = _player()
    moves: list[GameEvent] = []
    player.request_move(K_STATE, Side.CLIENT, moves.append)

    player.handle_line("oops")
    player.handle_line("0 0 100 10")
    player.handle_line("error")

    assert moves == [PacketSent(Side.CLIENT, Packet(0, 0, 100, 10))]
    assert written[-1] == "It is not your turn; the line was ignored."


@pytest.mark.small
def test_error_and_quit_work_and_quit_needs_no_turn() -> None:
    """Checks the two commands."""
    player, _, quits = _player()
    moves: list[GameEvent] = []
    player.handle_line("quit")
    player.request_move(K_STATE, Side.CLIENT, moves.append)
    player.handle_line("error")
    player.handle_end_of_input()

    assert moves == [ErrorDeclared(Side.CLIENT)]
    assert quits == ["quit", "quit"]


@pytest.mark.small
def test_the_screen_shows_no_validity_before_the_ruling() -> None:
    """Checks an impossible packet on screen, then the reason after ERROR."""
    table = MatchTable()
    lines: list[str] = []
    screen = Screen(lines.append, K_FORMATTER, Side.SERVER)
    table.play(PacketSent(Side.CLIENT, Packet(0, 0, 100, 10)))
    table.play(PacketSent(Side.SERVER, Packet(0, 10, 100, 20)))
    table.play(PacketSent(Side.CLIENT, Packet(10, 20, 50, 10)))
    for record in table.records[Side.SERVER].records:
        screen.on_record(record)

    before = "\n".join(lines)
    table.play(ErrorDeclared(Side.SERVER))
    screen.on_record(table.records[Side.SERVER].records[-1])

    assert "impossible" not in before and "WND-1" not in before
    assert "why impossible: WND-1: rwnd 50 is below the minimum 80" in lines[-1]
    assert "server 1 : 0 client" in lines[-1]
    assert lines[-1].isascii()


@pytest.mark.small
def test_the_log_file_holds_every_step(tmp_path: Path) -> None:
    """Checks the log written for the report."""
    table = MatchTable()
    table.play(PacketSent(Side.CLIENT, Packet(0, 0, 100, 10)))
    log = MatchLog(tmp_path / "out" / "match.log", K_FORMATTER)
    log.on_record(table.records[Side.SERVER].records[0])
    log.close()
    log.close()

    text = (tmp_path / "out" / "match.log").read_text(encoding="utf-8")
    assert "#1  client -> server   seq=0 ack=0 rwnd=100 len=10   [0.0 s]" in text


@pytest.mark.small
def test_an_unwritable_log_does_not_stop_the_match(tmp_path: Path) -> None:
    """Checks that a directory in place of the file is only warned about."""
    table = MatchTable()
    table.play(PacketSent(Side.CLIENT, Packet(0, 0, 100, 10)))

    MatchLog(tmp_path, K_FORMATTER).on_record(table.records[Side.SERVER].records[0])


@pytest.mark.small
def test_lines_are_split_however_the_bytes_arrive() -> None:
    """Checks Windows line ends, a last line without one and the end notice."""
    read_end, write_end = os.pipe()
    os.write(write_end, b"0 0 100 10\r\nerr")
    os.write(write_end, b"or\nquit")
    os.close(write_end)
    seen: list[str] = []

    LineReader(read_end, seen.append, lambda: seen.append("<end>")).read_all()
    os.close(read_end)

    assert seen == ["0 0 100 10", "error", "quit", "<end>"]


@pytest.mark.small
def test_history_follows_every_record_not_only_the_last_request() -> None:
    """Checks that history never lists what a ruling has since cancelled."""
    written: list[str] = []
    player = HumanPlayer(written.append, K_FORMATTER, lambda: None)
    table = MatchTable()
    table.play(PacketSent(Side.CLIENT, Packet(0, 0, 100, 10)))
    for record in table.records[Side.CLIENT].records:
        player.on_record(record)
    player.handle_line("history")
    assert "seq=0 ack=0 rwnd=100 len=10" in written[-1]

    table.play(PacketSent(Side.SERVER, Packet(0, 10, 100, 20)))
    table.play(PacketSent(Side.CLIENT, Packet(999, 20, 100, 10)))
    table.play(ErrorDeclared(Side.SERVER))
    for record in table.records[Side.CLIENT].records[1:]:
        player.on_record(record)
    player.handle_line("history")

    assert "seq=999" not in written[-1]
    assert "seq=0 ack=10" in written[-1]
