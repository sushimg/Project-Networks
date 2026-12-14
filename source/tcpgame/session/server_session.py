# server_session.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Runs the server: it alone orders events and keeps the response time."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import final

from tcpgame.game import (
    GameEvent,
    MatchEnded,
    PacketSent,
    Referee,
    ResponseTimedOut,
    RulingKind,
)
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
from tcpgame.session.match_session import K_LOGGER, K_POLL_SECONDS, MatchSession
from tcpgame.session.refusal_reason import explain_refusal
from tcpgame.session.state_digest import digest_state


@final
class ServerSession(MatchSession):
    """Commits its own events and the client's proposals, and creates timeouts."""

    def __init__(
        self,
        referee: Referee,
        link: PeerLink,
        player: Player,
        clock: Clock,
        time_limit_seconds: float,
        observers: Sequence[MatchObserver] = (),
        on_refused: Callable[[str], None] | None = None,
    ) -> None:
        """Keeps the response time on top of what every session needs."""
        super().__init__(Side.SERVER, referee, link, player, clock, observers, on_refused)
        self._time_limit = time_limit_seconds
        self._deadline: float | None = None
        self._history_changed_at = 0

    def _announce_start(self) -> None:
        """Tells the client the response time."""
        self._link.send(Settings(self._time_limit))

    def _submit(self, event: GameEvent) -> None:
        """Commits an event of the server's own player."""
        self._commit(event)

    def _receive(self, message: LinkMessage) -> None:
        """Takes a proposal; any other message is a protocol error."""
        if not isinstance(message, Proposal) or message.after_index > self._index:
            self._finish(False, "protocol error: the client sent an unexpected message")
            return
        reason = self._why_refused(message)
        if reason is None:
            self._commit(message.event)
            return
        K_LOGGER.debug("proposal refused: %s", reason)
        self._link.send(Refusal(message.after_index, reason))

    def _why_refused(self, proposal: Proposal) -> str | None:
        """Returns why the proposal may not be committed, or None."""
        event = proposal.event
        if event.side is not Side.CLIENT:
            return "the client may only send its own events"
        if isinstance(event, ResponseTimedOut):
            return "only the server creates a timeout"
        is_stale = proposal.after_index < self._history_changed_at
        if is_stale and not isinstance(event, MatchEnded):
            return "the packets changed before this arrived"
        if not self._referee.permits(self._state, event):
            return explain_refusal(self._state, event)
        return None

    def _commit(self, event: GameEvent) -> None:
        """Applies a permitted event, sends it and restarts the response time."""
        history = self._state.public.history
        outcome = self._referee.apply(self._state, event)
        self._link.send(Commit(self._index + 1, event, digest_state(outcome.state)))
        self._adopt(event, outcome)
        if outcome.state.public.history != history:
            self._history_changed_at = self._index
        is_wrong_error = any(item.kind is RulingKind.WRONG_ERROR for item in outcome.rulings)
        has_started = self._deadline is not None or isinstance(event, PacketSent)
        if has_started and not is_wrong_error:
            self._deadline = self._clock.now() + self._time_limit
        self._continue_after_commit()

    def _wait_seconds(self) -> float:
        """Returns the time to the deadline, at most the poll interval."""
        if self._deadline is None:
            return K_POLL_SECONDS
        return min(K_POLL_SECONDS, max(0.0, self._deadline - self._clock.now()))

    def _expire_if_due(self) -> None:
        """Commits a timeout of the obliged side once the deadline has passed."""
        if self._end is not None or self._deadline is None:
            return
        if self._clock.now() >= self._deadline:
            self._commit(ResponseTimedOut(self._state.public.obliged))
