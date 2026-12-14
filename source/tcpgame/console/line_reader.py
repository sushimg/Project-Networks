# line_reader.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Reads typed lines on a thread of its own."""

from __future__ import annotations

import os
import threading
from collections.abc import Callable
from typing import final

K_CHUNK_BYTES = 4096
K_LONGEST_LINE = 4096


@final
class LineReader:
    """Hands each line of a file descriptor to a handler until the input ends.

    It reads the descriptor itself: a thread blocked in ``sys.stdin`` can stop the
    interpreter from exiting.
    """

    def __init__(
        self,
        descriptor: int,
        on_line: Callable[[str], None],
        on_end: Callable[[], None],
    ) -> None:
        """Keeps the input and the two handlers."""
        self._descriptor = descriptor
        self._on_line = on_line
        self._on_end = on_end

    def start(self) -> None:
        """Begins reading in the background."""
        threading.Thread(target=self.read_all, name="keyboard", daemon=True).start()

    def read_all(self) -> None:
        """Reads until the end of input, then reports it."""
        pending = b""
        while True:
            try:
                chunk = os.read(self._descriptor, K_CHUNK_BYTES)
            except OSError:
                break
            if not chunk:
                break
            *lines, pending = (pending + chunk).split(b"\n")
            for line in lines:
                self._hand_over(line)
            pending = pending[-K_LONGEST_LINE:]
        if pending:
            self._hand_over(pending)
        self._on_end()

    def _hand_over(self, line: bytes) -> None:
        """Decodes one line and passes it on."""
        self._on_line(line.decode("utf-8", errors="replace").strip("\r\ufeff"))
