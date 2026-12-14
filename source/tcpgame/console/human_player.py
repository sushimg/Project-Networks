# human_player.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Plays one side from typed lines."""

from __future__ import annotations

import threading
from collections.abc import Callable
from typing import final

from tcpgame.console.command_parser import K_USAGE, Command, parse_line
from tcpgame.console.input_error import InputError
from tcpgame.console.record_formatter import RecordFormatter
from tcpgame.game import ErrorDeclared, GameEvent, PacketSent, PublicState
from tcpgame.ports import MatchObserver, MatchRecord, Player
from tcpgame.protocol import Packet, Side


@final
class HumanPlayer(Player, MatchObserver):
    """Prompts when a move is wanted and turns the next good line into an event."""

    def __init__(
        self,
        write: Callable[[str], None],
        formatter: RecordFormatter,
        on_quit: Callable[[], None],
    ) -> None:
        """Keeps where to prompt and what ``quit`` does, in or out of turn."""
        self._write = write
        self._formatter = formatter
        self._on_quit = on_quit
        self._lock = threading.Lock()
        self._submit: Callable[[GameEvent], None] | None = None
        self._side: Side | None = None
        self._state: PublicState | None = None

    def request_move(
        self,
        state: PublicState,
        side: Side,
        submit: Callable[[GameEvent], None],
    ) -> None:
        """Writes the prompt and waits for a typed line."""
        with self._lock:
            self._submit, self._side, self._state = submit, side, state
        if state.obliged is side:
            self._write(f"Your move ({side.value}). {K_USAGE}")
        else:
            self._write(
                f"Window update turn ({side.value}): the other side moves next. "
                "You may type error, send a 1 byte probe, or wait."
            )

    def on_record(self, record: MatchRecord) -> None:
        """Keeps the newest state, so ``history`` is right out of turn too."""
        with self._lock:
            self._state = record.state

    def withdraw(self) -> None:
        """Forgets the pending request."""
        with self._lock:
            self._submit = None

    def handle_line(self, line: str) -> None:
        """Acts on one typed line; safe to call from any thread."""
        if not line.strip():
            return
        try:
            command = parse_line(line)
        except InputError as error:
            self._write(str(error))
            return
        if command is Command.QUIT:
            self._on_quit()
        elif command is Command.HELP:
            self._write(K_USAGE)
        elif command is Command.HISTORY:
            self._show_history()
        else:
            self._move(command)

    def handle_end_of_input(self) -> None:
        """Ends the match when no more lines can come."""
        self._on_quit()

    def _move(self, command: Packet | Command) -> None:
        """Submits the packet or ERROR when a move is wanted."""
        with self._lock:
            submit, self._submit = self._submit, None
            side = self._side
        if submit is None or side is None:
            self._write("It is not your turn; the line was ignored.")
        elif isinstance(command, Packet):
            submit(PacketSent(side, command))
        else:
            submit(ErrorDeclared(side))

    def _show_history(self) -> None:
        """Writes the packets in force."""
        with self._lock:
            state = self._state
        if state is None or not state.history:
            self._write("No packet is in force yet.")
            return
        self._write("\n".join(f"  {self._formatter.packet(item)}" for item in state.history))
