# test_rules_referee.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Checks the promises of RulesReferee."""

from __future__ import annotations

from collections.abc import Mapping

import pytest

from tcpgame.game import (
    ErrorDeclared,
    GameEvent,
    MatchEnded,
    MatchState,
    PacketSent,
    PublicState,
    Referee,
    ResponseTimedOut,
    RulesReferee,
    Ruling,
    RulingKind,
    Score,
)
from tcpgame.protocol import Packet, SendConstraints, Side, TcpGameError, Transmission
from tests.support.match_table import real_referee
from tests.support.scripted_analyzer import ScriptedAnalyzer
from tests.support.scripted_validator import ScriptedValidator

K_VALID_PACKET = Packet(seq=0, ack=0, rwnd=100, length=10)
K_BAD_PACKET = Packet(seq=10, ack=20, rwnd=50, length=10)
K_FOLLOWUP_PACKET = Packet(seq=20, ack=20, rwnd=100, length=10)
K_PROBE_PACKET = Packet(seq=0, ack=0, rwnd=100, length=1)
K_ZERO_WINDOW_PACKET = Packet(seq=0, ack=0, rwnd=0, length=10)


def _make_referee(
    blocked_sides: frozenset[Side] = frozenset(),
    max_lengths: Mapping[Side, int] | None = None,
    impossible_packets: tuple[Packet, ...] = (),
) -> Referee:
    """Builds a referee whose analyzer returns fixed constraints for each side."""
    answers = {
        side: SendConstraints(
            next_seq=0,
            ack_choices=(0,),
            last_rwnd=100,
            max_length=(max_lengths or {}).get(side, 1 if side in blocked_sides else 100),
            is_blocked=side in blocked_sides,
        )
        for side in Side
    }
    return RulesReferee(ScriptedValidator(impossible_packets), ScriptedAnalyzer(answers))


def _state_for(side: Side) -> MatchState:
    """Builds an empty state in which ``side`` must act."""
    return MatchState(PublicState((), Score(), side, frozenset({side})))


def _record_suspect(referee: Referee, sender: Side) -> tuple[MatchState, tuple[Transmission, ...]]:
    """Records one impossible packet from ``sender`` and returns its prior history."""
    state = referee.initial_state()
    prefix: tuple[Transmission, ...] = ()
    if sender is Side.SERVER:
        state = referee.apply(state, PacketSent(Side.CLIENT, K_VALID_PACKET)).state
        prefix = (Transmission(Side.CLIENT, K_VALID_PACKET),)
    state = referee.apply(state, PacketSent(sender, K_BAD_PACKET)).state
    return state, prefix


def _apply_events(referee: Referee, events: tuple[GameEvent, ...]) -> MatchState:
    """Applies ``events`` in order and returns the final match state."""
    state = referee.initial_state()
    for event in events:
        state = referee.apply(state, event).state
    return state


@pytest.mark.small
def test_rules_referee_initial_state_starts_with_client() -> None:
    """Checks that the client has the first turn."""
    referee = _make_referee()

    assert referee.initial_state() == MatchState(
        PublicState((), Score(), Side.CLIENT, frozenset({Side.CLIENT}))
    )


@pytest.mark.small
@pytest.mark.parametrize("side", list(Side))
def test_rules_referee_packet_obliges_the_peer_when_unblocked(side: Side) -> None:
    """Checks that a packet gives the peer the next turn when neither side is blocked."""
    referee = _make_referee()
    outcome = referee.apply(_state_for(side), PacketSent(side, K_VALID_PACKET))

    assert outcome.state.public.obliged is side.peer
    assert outcome.state.public.may_act == frozenset({side.peer})


@pytest.mark.small
@pytest.mark.parametrize("max_length", [0, 1])
@pytest.mark.parametrize("sender", list(Side))
def test_rules_referee_keeps_window_closer_obliged_when_peer_is_blocked(
    sender: Side,
    max_length: int,
) -> None:
    """Checks that a window closer keeps the turn when its peer is blocked."""
    referee = _make_referee(
        blocked_sides=frozenset({sender.peer}),
        max_lengths={sender.peer: max_length},
    )
    outcome = referee.apply(_state_for(sender), PacketSent(sender, K_VALID_PACKET))

    assert outcome.state.public.obliged is sender
    assert outcome.state.public.may_act == frozenset({sender, sender.peer})


@pytest.mark.small
@pytest.mark.parametrize("sender", list(Side))
def test_rules_referee_penalizes_window_closer_on_timeout(sender: Side) -> None:
    """Checks that the window closer loses the point when its response expires."""
    referee = _make_referee(blocked_sides=frozenset({sender.peer}))
    state = referee.apply(_state_for(sender), PacketSent(sender, K_VALID_PACKET)).state

    outcome = referee.apply(state, ResponseTimedOut(sender))

    assert outcome.state.public.score == Score().add(sender, -1)
    assert outcome.state.public.obliged is sender
    assert outcome.rulings == (Ruling(RulingKind.TIMEOUT, ((sender, -1),)),)


@pytest.mark.small
@pytest.mark.parametrize("sender", list(Side))
def test_rules_referee_keeps_peer_turn_when_both_sides_are_blocked(sender: Side) -> None:
    """Checks that two blocked sides keep the normal peer turn."""
    referee = _make_referee(blocked_sides=frozenset(Side), max_lengths={side: 1 for side in Side})
    outcome = referee.apply(_state_for(sender), PacketSent(sender, K_VALID_PACKET))

    assert outcome.state.public.obliged is sender.peer
    assert outcome.state.public.may_act == frozenset({sender.peer})


@pytest.mark.small
@pytest.mark.parametrize("side", list(Side))
def test_rules_referee_timeout_penalizes_the_obliged_side(side: Side) -> None:
    """Checks that the obliged side loses a point without changing the turn."""
    referee = _make_referee()

    outcome = referee.apply(_state_for(side), ResponseTimedOut(side))

    assert outcome.state.public.score == Score().add(side, -1)
    assert outcome.state.public.obliged is side
    assert outcome.state.public.may_act == frozenset({side})
    assert outcome.rulings == (Ruling(RulingKind.TIMEOUT, ((side, -1),)),)


@pytest.mark.small
@pytest.mark.parametrize("obliged", list(Side))
def test_rules_referee_rejects_timeout_of_non_obliged_side(obliged: Side) -> None:
    """Checks that a timeout cannot penalize a side that does not owe a response."""
    referee = _make_referee()
    state = _state_for(obliged)
    event = ResponseTimedOut(obliged.peer)

    assert not referee.permits(state, event)
    with pytest.raises(TcpGameError):
        referee.apply(state, event)


@pytest.mark.small
@pytest.mark.parametrize("side", list(Side))
def test_rules_referee_ends_the_match_for_either_side(side: Side) -> None:
    """Checks that either side may end the match and no later event is permitted."""
    referee = _make_referee()
    outcome = referee.apply(referee.initial_state(), MatchEnded(side))

    assert outcome.state.public.is_over
    assert outcome.state.public.may_act == frozenset()
    assert not referee.permits(outcome.state, PacketSent(Side.CLIENT, K_VALID_PACKET))
    assert not referee.permits(outcome.state, MatchEnded(side.peer))


@pytest.mark.small
@pytest.mark.parametrize("sender", list(Side))
def test_rules_referee_allows_a_blocked_peer_to_send_a_zero_window_probe(sender: Side) -> None:
    """Checks that the blocked peer may send a probe during the window update turn."""
    peer = sender.peer
    referee = _make_referee(
        blocked_sides=frozenset({peer}),
        max_lengths={peer: 1},
    )
    state = referee.apply(_state_for(sender), PacketSent(sender, K_VALID_PACKET)).state

    outcome = referee.apply(state, PacketSent(peer, K_PROBE_PACKET))

    assert outcome.state.public.history[-1] == Transmission(peer, K_PROBE_PACKET)
    assert outcome.state.suspect_index is None


@pytest.mark.small
@pytest.mark.parametrize("sender", list(Side))
def test_rules_referee_allows_blocked_peer_to_catch_an_impossible_packet(sender: Side) -> None:
    """Checks that a blocked peer may declare ERROR during the window update turn."""
    peer = sender.peer
    referee = _make_referee(
        blocked_sides=frozenset({peer}),
        impossible_packets=(K_BAD_PACKET,),
    )
    state = referee.apply(_state_for(sender), PacketSent(sender, K_BAD_PACKET)).state

    outcome = referee.apply(state, ErrorDeclared(peer))

    assert outcome.rulings[0].kind is RulingKind.ERROR_CAUGHT
    assert outcome.state.public.score == Score().add(peer, 1)


@pytest.mark.small
@pytest.mark.parametrize("sender", list(Side))
def test_rules_referee_blocks_self_report_until_peer_can_catch_zero_window_packet(
    sender: Side,
) -> None:
    """Checks that a window closer cannot report its own last packet."""
    peer = sender.peer
    referee = _make_referee(
        blocked_sides=frozenset({peer}),
        impossible_packets=(K_ZERO_WINDOW_PACKET,),
    )
    state = referee.apply(_state_for(sender), PacketSent(sender, K_ZERO_WINDOW_PACKET)).state

    assert not referee.permits(state, ErrorDeclared(sender))
    state = referee.apply(state, PacketSent(sender, K_FOLLOWUP_PACKET)).state
    outcome = referee.apply(state, ErrorDeclared(peer))

    assert outcome.rulings[0].kind is RulingKind.ERROR_CAUGHT
    assert outcome.rulings[0].cancelled == (
        Transmission(sender, K_ZERO_WINDOW_PACKET),
        Transmission(sender, K_FOLLOWUP_PACKET),
    )


@pytest.mark.small
@pytest.mark.parametrize("sender", list(Side))
def test_rules_referee_catches_an_impossible_packet_and_restores_its_sender(sender: Side) -> None:
    """Checks that ERROR awards the peer a point and cancels from the suspect."""
    referee = _make_referee(impossible_packets=(K_BAD_PACKET,))
    state, prefix = _record_suspect(referee, sender)
    event = ErrorDeclared(sender.peer)

    outcome = referee.apply(state, event)

    expected_cancelled = (Transmission(sender, K_BAD_PACKET),)
    assert outcome.rulings == (
        Ruling(RulingKind.ERROR_CAUGHT, ((sender.peer, 1),), expected_cancelled),
    )
    assert outcome.state.public.history == prefix
    assert outcome.state.public.score == Score().add(sender.peer, 1)
    assert outcome.state.public.obliged is sender
    assert outcome.state.public.may_act == frozenset({sender})
    assert outcome.state.suspect_index is None


@pytest.mark.small
@pytest.mark.parametrize("sender", list(Side))
def test_rules_referee_awards_a_point_when_sender_reports_its_missed_packet(sender: Side) -> None:
    """Checks that ERROR awards the suspect's sender a point after a peer reply."""
    referee = _make_referee(impossible_packets=(K_BAD_PACKET,))
    state, prefix = _record_suspect(referee, sender)
    reply = Transmission(sender.peer, K_FOLLOWUP_PACKET)
    state = referee.apply(state, PacketSent(sender.peer, K_FOLLOWUP_PACKET)).state

    outcome = referee.apply(state, ErrorDeclared(sender))

    expected_cancelled = (Transmission(sender, K_BAD_PACKET), reply)
    assert outcome.rulings == (
        Ruling(RulingKind.ERROR_REPORTED, ((sender, 1),), expected_cancelled),
    )
    assert outcome.state.public.history == prefix
    assert outcome.state.public.score == Score().add(sender, 1)
    assert outcome.state.public.obliged is sender
    assert outcome.state.public.may_act == frozenset({sender})


@pytest.mark.small
@pytest.mark.parametrize("sender", list(Side))
def test_rules_referee_penalizes_both_sides_when_sender_misses_its_packet(sender: Side) -> None:
    """Checks that both sides lose a point when the suspect's sender continues."""
    referee = _make_referee(impossible_packets=(K_BAD_PACKET,))
    state, prefix = _record_suspect(referee, sender)
    reply = Transmission(sender.peer, K_FOLLOWUP_PACKET)
    state = referee.apply(state, PacketSent(sender.peer, K_FOLLOWUP_PACKET)).state

    outcome = referee.apply(state, PacketSent(sender, K_VALID_PACKET))

    expected_cancelled = (
        Transmission(sender, K_BAD_PACKET),
        reply,
        Transmission(sender, K_VALID_PACKET),
    )
    expected_score = Score().add(Side.SERVER, -1).add(Side.CLIENT, -1)
    assert outcome.rulings == (
        Ruling(
            RulingKind.ERROR_UNNOTICED,
            ((Side.SERVER, -1), (Side.CLIENT, -1)),
            expected_cancelled,
        ),
    )
    assert outcome.state.public.history == prefix
    assert outcome.state.public.score == expected_score
    assert outcome.state.public.obliged is sender
    assert outcome.state.public.may_act == frozenset({sender})
    assert outcome.state.suspect_index is None


@pytest.mark.small
@pytest.mark.parametrize("side", list(Side))
def test_rules_referee_penalizes_wrong_error_and_bars_another_error(side: Side) -> None:
    """Checks that a wrong ERROR costs a point and bars that side until it sends."""
    referee = _make_referee()
    state = _state_for(side)

    outcome = referee.apply(state, ErrorDeclared(side))

    assert outcome.rulings == (Ruling(RulingKind.WRONG_ERROR, ((side, -1),)),)
    assert outcome.state.public.history == state.public.history
    assert outcome.state.public.score == Score().add(side, -1)
    assert outcome.state.public.obliged is side
    assert outcome.state.public.may_act == frozenset({side})
    assert outcome.state.error_barred is side
    assert not referee.permits(outcome.state, ErrorDeclared(side))


@pytest.mark.small
@pytest.mark.parametrize("side", list(Side))
def test_rules_referee_clears_error_bar_after_that_side_sends(side: Side) -> None:
    """Checks that a packet clears its sender's wrong-ERROR bar."""
    referee = _make_referee()
    wrong_error = referee.apply(_state_for(side), ErrorDeclared(side)).state

    outcome = referee.apply(wrong_error, PacketSent(side, K_VALID_PACKET))

    assert outcome.state.error_barred is None
    assert referee.permits(outcome.state, ErrorDeclared(side.peer))


@pytest.mark.small
@pytest.mark.parametrize("side", list(Side))
@pytest.mark.parametrize("suspect_index", [None, 0])
def test_rules_referee_refuses_error_on_own_last_packet_independent_of_validity(
    side: Side,
    suspect_index: int | None,
) -> None:
    """Checks that the visible last-packet refusal ignores hidden packet validity."""
    referee = _make_referee()
    transmission = Transmission(side, K_BAD_PACKET)
    state = MatchState(
        PublicState(
            (transmission,),
            Score(),
            side,
            frozenset({side, side.peer}),
        ),
        suspect_index=suspect_index,
    )

    assert not referee.permits(state, ErrorDeclared(side))


@pytest.mark.small
def test_rules_referee_keeps_only_the_first_impossible_packet_as_suspect() -> None:
    """Checks that later impossible packets cannot replace the first suspect."""
    later_bad_packet = Packet(seq=20, ack=30, rwnd=40, length=15)
    referee = _make_referee(impossible_packets=(K_BAD_PACKET, later_bad_packet))
    state, prefix = _record_suspect(referee, Side.CLIENT)
    state = referee.apply(state, PacketSent(Side.SERVER, later_bad_packet)).state

    assert state.suspect_index == len(prefix)
    assert state.public.history == (
        *prefix,
        Transmission(Side.CLIENT, K_BAD_PACKET),
        Transmission(Side.SERVER, later_bad_packet),
    )


@pytest.mark.small
def test_rules_referee_accepts_an_impossible_packet_as_a_game_event() -> None:
    """Checks that a player may send an impossible packet as a trap."""
    referee = _make_referee(impossible_packets=(K_BAD_PACKET,))
    state = referee.initial_state()
    event = PacketSent(Side.CLIENT, K_BAD_PACKET)

    assert referee.permits(state, event)
    assert referee.apply(state, event).state.suspect_index == 0


@pytest.mark.small
def test_rules_referee_applies_the_slide_window_scenario_and_cancels_packet_three() -> None:
    """Checks the lecture example where a 50-byte window follows 20 received bytes."""
    referee = _make_referee(
        impossible_packets=(Packet(seq=10, ack=20, rwnd=50, length=10),),
    )
    packet_one = Packet(seq=0, ack=0, rwnd=100, length=10)
    packet_two = Packet(seq=0, ack=10, rwnd=100, length=20)
    packet_three = Packet(seq=10, ack=20, rwnd=50, length=10)
    state = referee.initial_state()
    state = referee.apply(state, PacketSent(Side.CLIENT, packet_one)).state
    state = referee.apply(state, PacketSent(Side.SERVER, packet_two)).state
    state = referee.apply(state, PacketSent(Side.CLIENT, packet_three)).state

    outcome = referee.apply(state, ErrorDeclared(Side.SERVER))

    assert outcome.rulings == (
        Ruling(
            RulingKind.ERROR_CAUGHT,
            ((Side.SERVER, 1),),
            (Transmission(Side.CLIENT, packet_three),),
        ),
    )
    assert outcome.state.public.history == (
        Transmission(Side.CLIENT, packet_one),
        Transmission(Side.SERVER, packet_two),
    )
    assert outcome.state.public.score == Score(server=1, client=0)


@pytest.mark.small
def test_rules_referee_replays_the_same_events_to_the_same_state() -> None:
    """Checks that applying one event list twice produces equal states."""
    referee = _make_referee()
    events = (
        PacketSent(Side.CLIENT, K_VALID_PACKET),
        PacketSent(Side.SERVER, K_FOLLOWUP_PACKET),
        ResponseTimedOut(Side.CLIENT),
        MatchEnded(Side.SERVER),
    )

    assert _apply_events(referee, events) == _apply_events(referee, events)


@pytest.mark.small
@pytest.mark.parametrize("closer", list(Side))
def test_rules_referee_restores_the_window_turn_after_cancelling_a_probe(closer: Side) -> None:
    """Checks that a cancelled packet of a blocked side does not oblige that side."""
    blocked = closer.peer
    referee = _make_referee(
        blocked_sides=frozenset({blocked}),
        max_lengths={blocked: 0},
        impossible_packets=(K_BAD_PACKET,),
    )
    state = referee.apply(_state_for(closer), PacketSent(closer, K_VALID_PACKET)).state
    state = referee.apply(state, PacketSent(blocked, K_BAD_PACKET)).state

    outcome = referee.apply(state, ErrorDeclared(closer))

    assert outcome.state.public.obliged is closer
    assert outcome.state.public.may_act == frozenset({closer, blocked})


def _after_a_missed_packet(bad: Packet, reply: Packet) -> MatchState:
    """Plays one exchange, then ``bad`` from the client and the server's ``reply``."""
    referee = real_referee()
    return _apply_events(
        referee,
        (
            PacketSent(Side.CLIENT, K_VALID_PACKET),
            PacketSent(Side.SERVER, Packet(seq=0, ack=10, rwnd=100, length=20)),
            PacketSent(Side.CLIENT, bad),
            PacketSent(Side.SERVER, reply),
        ),
    )


@pytest.mark.small
@pytest.mark.parametrize(
    "bad",
    [Packet(500, 20, 100, 10), Packet(10, 20, 100, 200)],
    ids=["seq-jump", "too-long"],
)
def test_rules_referee_gives_the_turn_back_after_a_missed_impossible_packet(bad: Packet) -> None:
    """Checks that the impossible packet itself never makes its sender look window blocked."""
    state = _after_a_missed_packet(bad, Packet(seq=20, ack=10, rwnd=100, length=10))

    assert state.public.obliged is Side.CLIENT
    assert state.public.may_act == frozenset({Side.CLIENT})


@pytest.mark.small
def test_rules_referee_keeps_the_window_turn_when_the_missing_reply_closes_it() -> None:
    """Checks that a real rwnd 0 in the reply still obliges the replying side."""
    state = _after_a_missed_packet(Packet(500, 20, 100, 10), Packet(20, 10, 0, 10))

    assert state.public.obliged is Side.SERVER
    assert state.public.may_act == frozenset({Side.SERVER, Side.CLIENT})
