# turn_taking_referee.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Alternates turns without judging packets, for tests of the session."""

from __future__ import annotations

from dataclasses import replace

from tcpgame.game import (
    GameEvent,
    MatchEnded,
    MatchState,
    Outcome,
    PacketSent,
    PublicState,
    ResponseTimedOut,
    Score,
)
from tcpgame.protocol import Side, TcpGameError, Transmission


class TurnTakingReferee:
    """Records packets and passes the turn; a ``Referee`` that never scores."""

    def initial_state(self) -> MatchState:
        """Returns an empty match in which the client moves first."""
        client = Side.CLIENT
        return MatchState(PublicState((), Score(), client, frozenset({client})))

    def permits(self, state: MatchState, event: GameEvent) -> bool:
        """Accepts a timeout of the obliged side and any event of a side that may act."""
        public = state.public
        if public.is_over:
            return False
        if isinstance(event, ResponseTimedOut):
            return event.side is public.obliged
        return event.side in public.may_act

    def apply(self, state: MatchState, event: GameEvent) -> Outcome:
        """Applies one permitted event.

        Raises:
            TcpGameError: ``permits`` is false for this state and event.
        """
        if not self.permits(state, event):
            raise TcpGameError(f"not permitted: {event}")
        public = state.public
        if isinstance(event, PacketSent):
            peer = event.side.peer
            public = replace(
                public,
                history=(*public.history, Transmission(event.side, event.packet)),
                obliged=peer,
                may_act=frozenset({peer}),
            )
        elif isinstance(event, MatchEnded):
            public = replace(public, may_act=frozenset(), is_over=True)
        return Outcome(MatchState(public))
