# screen.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Shows the match on the text screen."""

from __future__ import annotations

from collections.abc import Callable
from typing import final

from tcpgame.console.record_formatter import RecordFormatter
from tcpgame.game import PublicState
from tcpgame.ports import MatchObserver, MatchRecord
from tcpgame.protocol import Side


@final
class Screen(MatchObserver):
    """Writes each step, whose turn it is and the score; never says if a packet is valid."""

    def __init__(
        self, write: Callable[[str], None], formatter: RecordFormatter, side: Side
    ) -> None:
        """Keeps where to write and which side this program plays."""
        self._write = write
        self._formatter = formatter
        self._side = side
        self._time_limit: float | None = None

    def on_record(self, record: MatchRecord) -> None:
        """Writes the step and who must move next."""
        lines = self._formatter.record_lines(record)
        if not record.state.is_over:
            lines.append(f"    to move: {self._turn(record.state)}")
        self._write("\n".join(lines))

    def on_time_limit(self, seconds: float) -> None:
        """Writes the response time once it is known."""
        self._time_limit = seconds
        self._write(f"Response time limit: {seconds:g} s per turn.")

    def on_refused(self, reason: str) -> None:
        """Writes why a move was not accepted."""
        self._write(f"Not accepted: {reason}.")

    def show_end(self, reason: str, state: PublicState) -> None:
        """Writes why the program stops and the final score."""
        self._write(f"Stopped: {reason}.\nFinal score  {self._formatter.score(state.score)}")

    def _turn(self, state: PublicState) -> str:
        """Returns who is obliged, with the time limit when it is known."""
        who = "you" if state.obliged is self._side else "the other side"
        limit = "" if self._time_limit is None else f", within {self._time_limit:g} s"
        return f"{state.obliged.value} ({who}{limit})"
