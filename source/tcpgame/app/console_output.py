# console_output.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Writes whole blocks of text from any thread."""

from __future__ import annotations

import threading
from typing import TextIO, final


@final
class ConsoleOutput:
    """Keeps the blocks of different threads from mixing and flushes each one."""

    def __init__(self, stream: TextIO) -> None:
        """Keeps the stream."""
        self._stream = stream
        self._lock = threading.Lock()

    def __call__(self, text: str) -> None:
        """Writes ``text`` and a newline; a closed stream is ignored."""
        with self._lock:
            try:
                self._stream.write(text + "\n")
                self._stream.flush()
            except (OSError, ValueError):
                # The reader of our output has gone; the match itself can still finish.
                return
