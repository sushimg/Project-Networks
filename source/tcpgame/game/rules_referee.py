# rules_referee.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Implements deterministic turn, timeout and scoring rules."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace
from typing import final

from tcpgame.game.game_event import (
    ErrorDeclared,
    GameEvent,
    MatchEnded,
    PacketSent,
    ResponseTimedOut,
)
from tcpgame.game.match_state import MatchState
from tcpgame.game.outcome import Outcome
from tcpgame.game.public_state import PublicState
from tcpgame.game.referee import Referee
from tcpgame.game.ruling import Ruling, RulingKind
from tcpgame.game.score import Score
from tcpgame.protocol import (
    ConnectionAnalyzer,
    PacketValidator,
    Side,
    TcpGameError,
    Transmission,
)


@final
class RulesReferee(Referee):
    """Applies game rules through the shared ``Referee`` interface."""

    def __init__(self, validator: PacketValidator, analyzer: ConnectionAnalyzer) -> None:
        """Keeps the protocol checks used for packet judging and turn selection."""
        self._validator = validator
        self._analyzer = analyzer

    def initial_state(self) -> MatchState:
        """Returns an empty match in which the client moves first."""
        obliged, may_act = self._turn_after(())
        return MatchState(PublicState((), Score(), obliged, may_act))

    def permits(self, state: MatchState, event: GameEvent) -> bool:
        """Returns whether the event follows the visible turn and refusal rules."""
        public = state.public
        if public.is_over:
            return False
        if isinstance(event, MatchEnded):
            return True
        if isinstance(event, ResponseTimedOut):
            return event.side is public.obliged
        if isinstance(event, PacketSent):
            return event.side in public.may_act
        if isinstance(event, ErrorDeclared):
            if public.history and public.history[-1].sender is event.side:
                return False
            if state.error_barred is event.side:
                return False
            return event.side in public.may_act
        return False

    def apply(self, state: MatchState, event: GameEvent) -> Outcome:
        """Returns the result of one permitted event.

        Raises:
            TcpGameError: ``permits`` is false for this state and event.
        """
        if not self.permits(state, event):
            raise TcpGameError(f"not permitted: {event}")
        if isinstance(event, PacketSent):
            return self._apply_packet(state, event)
        if isinstance(event, ErrorDeclared):
            return self._apply_error(state, event)
        if isinstance(event, ResponseTimedOut):
            return self._apply_timeout(state, event)
        if isinstance(event, MatchEnded):
            return self._apply_match_ended(state)
        raise TcpGameError(f"unknown event: {event}")

    def _apply_packet(self, state: MatchState, event: PacketSent) -> Outcome:
        """Records the packet and applies an unnoticed-error ruling when needed."""
        public = state.public
        transmission = Transmission(event.side, event.packet)
        error_barred = None if state.error_barred is event.side else state.error_barred

        if state.suspect_index is not None:
            suspect = public.history[state.suspect_index]
            if suspect.sender is event.side and self._peer_has_replied(
                public.history,
                state.suspect_index,
            ):
                return self._cancel_suspect(
                    state,
                    state.suspect_index,
                    RulingKind.ERROR_UNNOTICED,
                    ((Side.SERVER, -1), (Side.CLIENT, -1)),
                    (transmission,),
                    error_barred,
                )

        history = (*public.history, transmission)
        suspect_index = state.suspect_index
        if suspect_index is None and self._validator.violations(public.history, transmission):
            suspect_index = len(public.history)

        obliged, may_act = self._next_turn(self._turn_basis(history, suspect_index), event.side)
        next_public = replace(
            public,
            history=history,
            obliged=obliged,
            may_act=may_act,
        )
        return Outcome(MatchState(next_public, suspect_index, error_barred))

    def _apply_error(self, state: MatchState, event: ErrorDeclared) -> Outcome:
        """Awards the ERROR point or penalizes a wrong declaration."""
        if state.suspect_index is None:
            public = replace(state.public, score=state.public.score.add(event.side, -1))
            ruling = Ruling(RulingKind.WRONG_ERROR, ((event.side, -1),))
            return Outcome(MatchState(public, None, event.side), (ruling,))

        return self._cancel_suspect(
            state,
            state.suspect_index,
            RulingKind.ERROR_CAUGHT
            if state.public.history[state.suspect_index].sender is event.side.peer
            else RulingKind.ERROR_REPORTED,
            ((event.side, 1),),
            (),
            state.error_barred,
        )

    def _apply_timeout(self, state: MatchState, event: ResponseTimedOut) -> Outcome:
        """Deducts a point without changing the obliged turn."""
        public = replace(state.public, score=state.public.score.add(event.side, -1))
        ruling = Ruling(RulingKind.TIMEOUT, ((event.side, -1),))
        return Outcome(MatchState(public, state.suspect_index, state.error_barred), (ruling,))

    def _apply_match_ended(self, state: MatchState) -> Outcome:
        """Marks the match over and removes every remaining turn."""
        public = replace(state.public, may_act=frozenset(), is_over=True)
        return Outcome(MatchState(public, state.suspect_index, state.error_barred))

    def _cancel_suspect(
        self,
        state: MatchState,
        suspect_index: int,
        kind: RulingKind,
        points: tuple[tuple[Side, int], ...],
        extra_cancelled: tuple[Transmission, ...],
        error_barred: Side | None,
    ) -> Outcome:
        """Cuts history at the first impossible packet and restores the turn of that point."""
        public = state.public
        cancelled = (*public.history[suspect_index:], *extra_cancelled)
        score = public.score
        for side, delta in points:
            score = score.add(side, delta)
        history = public.history[:suspect_index]
        obliged, may_act = self._turn_after(history)
        next_public = PublicState(history, score, obliged, may_act, public.is_over)
        ruling = Ruling(kind, points, cancelled)
        return Outcome(MatchState(next_public, None, error_barred), (ruling,))

    def _turn_after(
        self,
        history: Sequence[Transmission],
    ) -> tuple[Side, frozenset[Side]]:
        """Returns who is obliged and who may act when ``history`` is in force."""
        if not history:
            return Side.CLIENT, frozenset({Side.CLIENT})
        return self._next_turn(history, history[-1].sender)

    def _next_turn(
        self,
        history: Sequence[Transmission],
        sender: Side,
    ) -> tuple[Side, frozenset[Side]]:
        """Chooses whether the peer or a window closer owes the next response."""
        peer = sender.peer
        sender_constraints = self._analyzer.constraints(history, sender)
        peer_constraints = self._analyzer.constraints(history, peer)
        if peer_constraints.is_blocked and not sender_constraints.is_blocked:
            return sender, frozenset({sender, peer})
        return peer, frozenset({peer})

    def _turn_basis(
        self,
        history: Sequence[Transmission],
        suspect_index: int | None,
    ) -> Sequence[Transmission]:
        """Returns the packets that decide the turn after the last one of ``history``.

        Once the peer has answered a missed impossible packet, the numbers that packet claimed
        must not make its sender look window blocked: the sender moves next, with ERROR or a
        packet.
        """
        if suspect_index is None or history[-1].sender is history[suspect_index].sender:
            return history
        culprit = history[suspect_index].sender
        later = history[suspect_index:]
        return (*history[:suspect_index], *(item for item in later if item.sender is not culprit))

    def _peer_has_replied(
        self,
        history: Sequence[Transmission],
        suspect_index: int,
    ) -> bool:
        """Checks whether the peer sent a packet after the first suspect."""
        sender = history[suspect_index].sender
        return any(
            transmission.sender is sender.peer for transmission in history[suspect_index + 1 :]
        )
