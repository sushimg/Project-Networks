# match_table.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Seats two real sessions at one in-memory link and drives them without threads."""

from __future__ import annotations

from tcpgame.game import GameEvent, PublicState, Referee, RulesReferee
from tcpgame.ports import Player
from tcpgame.protocol import HistoryConnectionAnalyzer, RuleBasedValidator, Side
from tcpgame.session import ClientSession, MatchSession, ServerSession
from tests.support.manual_clock import ManualClock
from tests.support.manual_player import ManualPlayer
from tests.support.memory_peer_link import MemoryPeerLink
from tests.support.record_list import RecordList


def real_referee() -> Referee:
    """Returns a referee wired to the real protocol rules."""
    analyzer = HistoryConnectionAnalyzer()
    return RulesReferee(RuleBasedValidator(analyzer), analyzer)


class MatchTable:
    """Runs a server and a client session; the test plays the moves and moves the clock."""

    def __init__(
        self,
        server_player: Player | None = None,
        client_player: Player | None = None,
        referee: Referee | None = None,
        time_limit: float = 60.0,
    ) -> None:
        """Starts both sessions and delivers the opening messages."""
        self.clock = ManualClock()
        self.manual = {side: ManualPlayer() for side in Side}
        self.records = {side: RecordList() for side in Side}
        self.refusals: dict[Side, list[str]] = {side: [] for side in Side}
        self.time_limits: list[float] = []
        server_link, client_link = MemoryPeerLink.pair()
        self.links = {Side.SERVER: server_link, Side.CLIENT: client_link}
        referee = referee or real_referee()
        self.server = ServerSession(
            referee,
            server_link,
            server_player or self.manual[Side.SERVER],
            self.clock,
            time_limit,
            (self.records[Side.SERVER],),
            self.refusals[Side.SERVER].append,
        )
        self.client = ClientSession(
            referee,
            client_link,
            client_player or self.manual[Side.CLIENT],
            self.clock,
            (self.records[Side.CLIENT],),
            self.refusals[Side.CLIENT].append,
            self.time_limits.append,
        )
        self.sessions: dict[Side, MatchSession] = {
            Side.SERVER: self.server,
            Side.CLIENT: self.client,
        }
        self.server.start()
        self.client.start()
        self.settle()

    @property
    def public(self) -> PublicState:
        """Returns the state both programs share, after checking that they do."""
        assert self.server.state == self.client.state
        return self.server.state.public

    def settle(self) -> None:
        """Delivers until neither side has anything left to handle."""
        while self.server.process_pending() + self.client.process_pending():
            pass

    def play(self, event: GameEvent) -> None:
        """Lets the side of ``event`` answer its request, then settles."""
        self.manual[event.side].play(event)
        self.settle()

    def wait(self, seconds: float) -> None:
        """Lets time pass, then settles."""
        self.clock.advance(seconds)
        self.settle()
