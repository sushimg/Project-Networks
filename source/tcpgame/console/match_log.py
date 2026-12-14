# match_log.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Writes the match to a text file for the report."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import TextIO, final

from tcpgame.console.record_formatter import RecordFormatter
from tcpgame.ports import MatchObserver, MatchRecord

K_LOGGER = logging.getLogger("tcpgame.console")


@final
class MatchLog(MatchObserver):
    """Appends each step with its time; a file that cannot be written is only warned about."""

    def __init__(self, path: Path, formatter: RecordFormatter) -> None:
        """Creates the file, replacing an earlier match."""
        self._path = path
        self._formatter = formatter
        self._file: TextIO | None = None
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            self._file = path.open("w", encoding="utf-8")
        except OSError as error:
            K_LOGGER.warning("cannot write the log %s: %s; the match goes on", path, error)

    def on_record(self, record: MatchRecord) -> None:
        """Writes one step."""
        if self._file is None:
            return
        lines = self._formatter.record_lines(record)
        lines[0] = f"{lines[0]}   [{record.at_seconds:.1f} s]"
        try:
            self._file.write("\n".join(lines) + "\n")
            self._file.flush()
        except OSError as error:
            K_LOGGER.warning("cannot write the log %s: %s; logging stops", self._path, error)
            self.close()

    def close(self) -> None:
        """Closes the file; calling it twice is allowed."""
        if self._file is not None:
            self._file.close()
            self._file = None
