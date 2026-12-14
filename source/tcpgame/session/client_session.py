# client_session.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Runs the client: it proposes, and changes its state only on a commit."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import final

from tcpgame.game import GameEvent, Referee
from tcpgame.ports import (
    Clock,
    Commit,
    LinkMessage,
    MatchObserver,
    PeerLink,
    Player,
    Proposal,
    Refusal,
    Settings,
)
from tcpgame.protocol import Side
from tcpgame.session.match_session import K_POLL_SECONDS, MatchSession
from tcpgame.session.state_digest import digest_state


@final
class ClientSession(MatchSession):
    """Applies the server's order of events and proves the states agree."""

    def __init__(
        self,
        referee: Referee,
        link: PeerLink,
        player: Player,
        clock: Clock,
        observers: Sequence[MatchObserver] = (),
        on_refused: Callable[[str], None] | None = None,
        on_time_limit: Callable[[float], None] | None = None,
    ) -> None:
        """Keeps the callback for the server's response time."""
        super().__init__(Side.CLIENT, referee, link, player, clock, observers, on_refused)
        self._on_time_limit = on_time_limit

    def _announce_start(self) -> None:
        """Sends nothing; the server leads."""

    def _submit(self, event: GameEvent) -> None:
        """Proposes an event of the client's own player."""
        self._link.send(Proposal(event, self._index))

    def _receive(self, message: LinkMessage) -> None:
        """Takes a commit, a refusal or the settings; a proposal is a protocol error."""
        if isinstance(message, Commit):
            self._apply(message)
        elif isinstance(message, Refusal):
            if message.after_index == self._index:
                self._refuse(f"the server refused: {message.reason}")
        elif isinstance(message, Settings):
            if self._on_time_limit is not None:
                self._on_time_limit(message.time_limit_seconds)
        else:
            self._finish(False, "protocol error: the server sent an unexpected message")

    def _apply(self, commit: Commit) -> None:
        """Applies the next commit and compares the resulting state with the server's."""
        if commit.index != self._index + 1:
            self._finish(False, f"protocol error: commit {commit.index} after {self._index}")
            return
        if not self._referee.permits(self._state, commit.event):
            self._finish(False, f"protocol error: commit {commit.index} is not permitted here")
            return
        outcome = self._referee.apply(self._state, commit.event)
        if digest_state(outcome.state) != commit.digest:
            self._finish(False, f"the two programs disagree at event {commit.index}")
            return
        self._adopt(commit.event, outcome)
        self._continue_after_commit()

    def _wait_seconds(self) -> float:
        """Returns the poll interval; the client keeps no deadline."""
        return K_POLL_SECONDS

    def _expire_if_due(self) -> None:
        """Does nothing; only the server creates timeouts."""
