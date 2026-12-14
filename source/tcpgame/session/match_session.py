# match_session.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Runs the loop both programs share: one thread, one queue, one state."""

from __future__ import annotations

import abc
import logging
import queue
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import final

from tcpgame.game import GameEvent, MatchEnded, MatchState, Outcome, Referee
from tcpgame.ports import (
    Clock,
    LinkClosed,
    LinkMessage,
    MatchObserver,
    MatchRecord,
    PeerLink,
    Player,
)
from tcpgame.protocol import Side
from tcpgame.session.refusal_reason import explain_refusal
from tcpgame.session.session_end import SessionEnd

K_LOGGER = logging.getLogger("tcpgame.session")
K_POLL_SECONDS = 0.2
"""Longest wait for one item, so that the loop notices Ctrl+C and the deadline."""


@final
@dataclass(frozen=True, slots=True)
class _PlayerMove:
    """Holds an event a player submitted for one request."""

    ticket: int
    event: GameEvent


@final
@dataclass(frozen=True, slots=True)
class _EndRequested:
    """Says that this program's user wants to stop, in or out of turn."""


class MatchSession(abc.ABC):
    """Owns the state of one side; the peer link and the player only post to its queue."""

    def __init__(
        self,
        side: Side,
        referee: Referee,
        link: PeerLink,
        player: Player,
        clock: Clock,
        observers: Sequence[MatchObserver] = (),
        on_refused: Callable[[str], None] | None = None,
    ) -> None:
        """Keeps the collaborators; nothing runs before ``start``."""
        self._side = side
        self._referee = referee
        self._link = link
        self._player = player
        self._clock = clock
        self._observers = tuple(observers)
        self._on_refused = on_refused
        self._queue: queue.SimpleQueue[_PlayerMove | _EndRequested | LinkMessage] = (
            queue.SimpleQueue()
        )
        self._state = referee.initial_state()
        self._index = 0
        self._ticket = 0
        self._started_at = 0.0
        self._end: SessionEnd | None = None

    @property
    def state(self) -> MatchState:
        """Returns the state after the last commit this program applied."""
        return self._state

    @property
    def end(self) -> SessionEnd | None:
        """Returns how the session finished, or None while it runs."""
        return self._end

    def run(self) -> SessionEnd:
        """Runs until the match ends or the link fails."""
        self.start()
        while self._end is None:
            try:
                item = self._queue.get(timeout=self._wait_seconds())
            except queue.Empty:
                pass
            else:
                self._handle(item)
            self._expire_if_due()
        return self._end

    def start(self) -> None:
        """Starts listening to the peer and asks for the first move."""
        self._started_at = self._clock.now()
        self._link.start(self._queue.put)
        self._announce_start()
        self._request_move()

    def process_pending(self) -> int:
        """Handles everything queued without waiting and returns how many items there were."""
        handled = 0
        while not self._queue.empty():
            self._handle(self._queue.get())
            handled += 1
        self._expire_if_due()
        return handled

    def end_match(self) -> None:
        """Asks to end the match; safe to call from any thread and at any time."""
        self._queue.put(_EndRequested())

    @abc.abstractmethod
    def _announce_start(self) -> None:
        """Sends what the peer must know before the first move."""

    @abc.abstractmethod
    def _submit(self, event: GameEvent) -> None:
        """Takes a permitted event of this side."""

    @abc.abstractmethod
    def _receive(self, message: LinkMessage) -> None:
        """Takes one message of the peer."""

    @abc.abstractmethod
    def _wait_seconds(self) -> float:
        """Returns how long the loop may wait for the next item."""

    @abc.abstractmethod
    def _expire_if_due(self) -> None:
        """Acts on a passed deadline."""

    def _handle(self, item: _PlayerMove | _EndRequested | LinkMessage) -> None:
        """Dispatches one queued item; a finished session ignores it."""
        if self._end is not None:
            return
        if isinstance(item, _PlayerMove):
            self._take_move(item)
        elif isinstance(item, _EndRequested):
            self._submit(MatchEnded(self._side))
        elif isinstance(item, LinkClosed):
            self._finish(False, item.reason)
        else:
            self._receive(item)

    def _take_move(self, move: _PlayerMove) -> None:
        """Accepts the answer to the newest request and asks again when it is refused."""
        if move.ticket != self._ticket:
            return
        self._ticket += 1
        event = move.event
        if event.side is self._side and self._referee.permits(self._state, event):
            self._submit(event)
            return
        self._refuse(explain_refusal(self._state, event))

    def _refuse(self, reason: str) -> None:
        """Reports a refused move and asks the player again."""
        K_LOGGER.debug("move refused: %s", reason)
        if self._on_refused is not None:
            self._on_refused(reason)
        self._request_move()

    def _request_move(self) -> None:
        """Replaces any pending request with one for the current state."""
        self._ticket += 1
        self._player.withdraw()
        public = self._state.public
        if self._end is not None or public.is_over or self._side not in public.may_act:
            return
        ticket = self._ticket
        self._player.request_move(
            public,
            self._side,
            lambda event: self._queue.put(_PlayerMove(ticket, event)),
        )

    def _adopt(self, event: GameEvent, outcome: Outcome) -> None:
        """Makes a committed outcome current and tells the observers."""
        self._state = outcome.state
        self._index += 1
        record = MatchRecord(
            self._index,
            self._clock.now() - self._started_at,
            event,
            outcome.state.public,
            outcome.rulings,
        )
        for observer in self._observers:
            try:
                observer.on_record(record)
            except Exception:
                # A broken view must not end a match that is otherwise sound.
                K_LOGGER.exception("a view failed on event %d; the match goes on", record.index)

    def _continue_after_commit(self) -> None:
        """Finishes an ended match, or asks for the next move."""
        if self._state.public.is_over:
            self._finish(True, "the match ended")
        else:
            self._request_move()

    def _finish(self, is_completed: bool, reason: str) -> None:
        """Records the end once and withdraws the player."""
        if self._end is None:
            self._end = SessionEnd(is_completed, reason)
            self._player.withdraw()
