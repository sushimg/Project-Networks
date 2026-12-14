# test_sessions.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Checks that the two sessions keep one history and one score."""

from __future__ import annotations

import pytest

from tcpgame.game import (
    ErrorDeclared,
    MatchEnded,
    PacketSent,
    ResponseTimedOut,
    RulingKind,
    Score,
)
from tcpgame.ports import Commit, LinkClosed, Proposal, Settings
from tcpgame.protocol import Packet, Side
from tcpgame.session import SessionEnd
from tests.support.match_table import MatchTable
from tests.support.scripted_player import ScriptedPlayer
from tests.support.turn_taking_referee import TurnTakingReferee

K_FIRST = PacketSent(Side.CLIENT, Packet(0, 0, 100, 10))
K_REPLY = PacketSent(Side.SERVER, Packet(0, 10, 100, 20))


@pytest.mark.small
def test_scripted_players_reach_the_same_history_on_both_sides() -> None:
    """Checks a whole exchange with the shared doubles."""
    table = MatchTable(
        server_player=ScriptedPlayer([K_REPLY, MatchEnded(Side.SERVER)]),
        client_player=ScriptedPlayer([K_FIRST, K_FIRST]),
        referee=TurnTakingReferee(),
    )

    assert len(table.public.history) == 3
    assert table.records[Side.SERVER].records[-1].index == 4
    assert table.client.end is not None and table.client.end.is_completed
    assert table.server.end == table.client.end


@pytest.mark.small
def test_the_client_learns_the_time_limit() -> None:
    """Checks the settings message."""
    assert MatchTable(time_limit=45).time_limits == [45]


@pytest.mark.small
def test_the_obliged_side_loses_a_point_for_each_expired_limit() -> None:
    """Checks that the timer starts with the first packet and restarts after a timeout."""
    table = MatchTable()
    table.wait(1000)
    assert table.public.score == Score()

    table.play(K_FIRST)
    table.wait(59.9)
    assert table.public.score == Score()
    table.wait(0.1)
    assert table.public.score == Score(server=-1)
    table.wait(60)
    assert table.public.score == Score(server=-2)
    assert table.records[Side.CLIENT].records[-1].event == ResponseTimedOut(Side.SERVER)


@pytest.mark.small
def test_a_wrong_error_does_not_restart_the_timer() -> None:
    """Checks that a wrong ERROR cannot buy time."""
    table = MatchTable()
    table.play(K_FIRST)
    table.wait(40)
    table.play(ErrorDeclared(Side.SERVER))
    table.wait(20)

    kinds = [record.rulings[0].kind for record in table.records[Side.CLIENT].records[1:]]
    assert kinds == [RulingKind.WRONG_ERROR, RulingKind.TIMEOUT]
    assert table.public.score == Score(server=-2)


@pytest.mark.small
@pytest.mark.parametrize("side", list(Side))
def test_either_side_may_end_the_match_out_of_turn(side: Side) -> None:
    """Checks that quitting does not wait for a move request."""
    table = MatchTable()
    table.sessions[side].end_match()
    table.settle()

    assert table.public.is_over
    assert table.server.end == table.client.end
    assert table.server.end is not None and table.server.end.is_completed


@pytest.mark.small
def test_a_refused_move_is_explained_and_asked_again() -> None:
    """Checks that the match cannot stall on a refused event."""
    table = MatchTable()
    table.play(K_FIRST)
    table.play(K_REPLY)
    table.play(PacketSent(Side.CLIENT, Packet(10, 20, 100, 10)))
    table.play(ErrorDeclared(Side.SERVER))
    table.play(ErrorDeclared(Side.SERVER))

    assert table.refusals[Side.SERVER] == ["your last ERROR was wrong; send a packet first"]
    assert table.manual[Side.SERVER].is_asked


@pytest.mark.small
def test_a_probe_crossing_a_window_update_is_dropped_unjudged() -> None:
    """Checks that a packet is never judged against packets its sender had not seen."""
    table = MatchTable()
    table.play(PacketSent(Side.CLIENT, Packet(0, 0, 100, 100)))
    table.play(PacketSent(Side.SERVER, Packet(0, 100, 0, 20)))
    table.play(PacketSent(Side.SERVER, Packet(20, 100, 100, 1)))
    probe = PacketSent(Side.CLIENT, Packet(100, 0, 100, 1))
    table.links[Side.CLIENT].send(Proposal(probe, 2))
    table.settle()

    assert len(table.public.history) == 3
    assert table.server.state.suspect_index is None


@pytest.mark.small
def test_a_stale_proposal_changes_nothing() -> None:
    """Checks the refusal of a packet built on an older history."""
    table = MatchTable()
    table.play(K_FIRST)
    table.links[Side.CLIENT].send(Proposal(K_FIRST, 0))
    table.settle()

    assert len(table.public.history) == 1


@pytest.mark.small
@pytest.mark.parametrize(
    "message",
    [
        Proposal(PacketSent(Side.SERVER, Packet(0, 0, 100, 1)), 0),
        Proposal(ResponseTimedOut(Side.CLIENT), 0),
    ],
)
def test_the_server_refuses_events_the_client_may_not_create(message: Proposal) -> None:
    """Checks that the client cannot speak for the server or invent a timeout."""
    table = MatchTable()
    table.links[Side.CLIENT].send(message)
    table.settle()

    assert table.public.history == ()
    assert table.public.score == Score()
    assert table.server.end is None


@pytest.mark.small
@pytest.mark.parametrize(
    ("sender", "message"),
    [
        (Side.CLIENT, Settings(1)),
        (Side.CLIENT, Proposal(K_FIRST, 7)),
        (Side.SERVER, Proposal(K_FIRST, 0)),
        (Side.SERVER, Commit(5, K_FIRST, "0")),
        (Side.SERVER, Commit(1, K_REPLY, "0")),
        (Side.SERVER, Commit(1, K_FIRST, "0")),
    ],
)
def test_protocol_misuse_ends_the_receiving_side(sender: Side, message: Proposal) -> None:
    """Checks unexpected kinds, index gaps, impossible commits and a wrong digest."""
    table = MatchTable()
    table.links[sender].send(message)
    table.settle()

    end = table.sessions[sender.peer].end
    assert end is not None and not end.is_completed


@pytest.mark.small
def test_a_lost_connection_ends_the_session_with_its_reason() -> None:
    """Checks that a disconnect is one line, not an exception."""
    table = MatchTable()
    table.links[Side.CLIENT].close()
    table.settle()

    assert table.server.end == SessionEnd(False, "peer closed")
    assert not table.manual[Side.SERVER].is_asked


@pytest.mark.small
def test_messages_after_the_end_are_ignored() -> None:
    """Checks that a late link failure does not replace a normal ending."""
    table = MatchTable()
    table.server.end_match()
    table.settle()
    table.links[Side.CLIENT].send(LinkClosed("late"))
    table.settle()

    assert table.server.end is not None and table.server.end.is_completed
