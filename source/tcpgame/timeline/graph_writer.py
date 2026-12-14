# graph_writer.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Saves the graph after every record, on a thread of its own."""

from __future__ import annotations

import logging
import queue
import threading
from pathlib import Path
from typing import final

from tcpgame.ports import MatchObserver, MatchRecord
from tcpgame.timeline.graph_renderer import GraphRenderer
from tcpgame.timeline.timeline_builder import build_timeline

K_LOGGER = logging.getLogger("tcpgame.timeline")
K_FLUSH_WAIT_SECONDS = 30.0


@final
class GraphWriter(MatchObserver):
    """Keeps the PNG up to date without delaying the session; skips what it cannot keep up with."""

    def __init__(self, path: Path, renderer: GraphRenderer) -> None:
        """Starts the drawing thread."""
        self._path = path
        self._renderer = renderer
        self._queue: queue.SimpleQueue[MatchRecord | None] = queue.SimpleQueue()
        self._thread = threading.Thread(target=self._work, name="graph", daemon=True)
        self._thread.start()

    def on_record(self, record: MatchRecord) -> None:
        """Queues one record and returns at once."""
        self._queue.put(record)

    def close(self) -> None:
        """Draws what is left and stops; calling it twice is allowed."""
        self._queue.put(None)
        self._thread.join(K_FLUSH_WAIT_SECONDS)

    def _work(self) -> None:
        """Draws once for every batch of records that has arrived."""
        records: list[MatchRecord] = []
        is_open = True
        while is_open:
            batch = [self._queue.get()]
            while not self._queue.empty():
                batch.append(self._queue.get())
            is_open = None not in batch
            added = [record for record in batch if record is not None]
            if not added:
                continue
            records.extend(added)
            try:
                self._renderer.save(build_timeline(records), self._path)
            except OSError as error:
                K_LOGGER.warning(
                    "cannot write the graph %s: %s; trying again later", self._path, error
                )
