# game_process.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Runs one program of the game as a process a test or a script can type into."""

from __future__ import annotations

import os
import queue
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

K_ROOT = Path(__file__).resolve().parents[2]
K_WAIT_SECONDS = 20.0


class GameProcess:
    """Collects the output of ``python -m tcpgame`` and writes its keyboard."""

    def __init__(self, arguments: list[str], folder: Path) -> None:
        """Starts the program in ``folder``, where it writes ``out/``."""
        environment = {**os.environ, "PYTHONPATH": str(K_ROOT / "source"), "MPLBACKEND": "Agg"}
        self._process = subprocess.Popen(
            [sys.executable, "-u", "-m", "tcpgame", *arguments],
            cwd=folder,
            env=environment,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
        )
        self._lines: queue.SimpleQueue[str | None] = queue.SimpleQueue()
        self.output: list[str] = []
        self._seen = 0
        threading.Thread(target=self._read, daemon=True).start()

    def wait_for(self, pattern: str) -> re.Match[str]:
        """Returns the first match of ``pattern`` in a line not matched before.

        Raises:
            AssertionError: no such line arrives in time.
        """
        deadline = time.monotonic() + K_WAIT_SECONDS
        while True:
            while self._seen < len(self.output):
                found = re.search(pattern, self.output[self._seen])
                self._seen += 1
                if found:
                    return found
            try:
                line = self._lines.get(timeout=max(0.0, deadline - time.monotonic()))
            except queue.Empty:
                line = None
            if line is None:
                text = "\n".join(self.output)
                raise AssertionError(f"no line matches {pattern!r} in:\n{text}")
            self.output.append(line)

    def type(self, text: str) -> None:
        """Types one line."""
        assert self._process.stdin is not None
        self._process.stdin.write(text + "\n")
        self._process.stdin.flush()

    def finish(self) -> int:
        """Waits for the program to exit and returns its code."""
        code = self._process.wait(K_WAIT_SECONDS)
        while (line := self._lines.get(timeout=K_WAIT_SECONDS)) is not None:
            self.output.append(line)
        return code

    def stop(self) -> None:
        """Kills the program if it still runs."""
        if self._process.poll() is None:
            self._process.kill()
            self._process.wait(K_WAIT_SECONDS)

    def _read(self) -> None:
        """Queues each output line, then None."""
        assert self._process.stdout is not None
        for line in self._process.stdout:
            self._lines.put(line.rstrip("\n"))
        self._lines.put(None)
