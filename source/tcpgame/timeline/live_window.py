# live_window.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Shows the graph in a window that follows the match."""

from __future__ import annotations

import queue
from collections.abc import Callable
from typing import final

from tcpgame.ports import MatchObserver, MatchRecord
from tcpgame.protocol import TcpGameError
from tcpgame.timeline.graph_renderer import GraphRenderer
from tcpgame.timeline.timeline_builder import build_timeline

K_WINDOW_ROWS = 18
K_REFRESH_SECONDS = 0.2


@final
class LiveWindow(MatchObserver):
    """Draws on the main thread what the session thread records."""

    def __init__(self, renderer: GraphRenderer) -> None:
        """Opens the window; call it on the main thread.

        Raises:
            TcpGameError: this machine cannot open a window.
        """
        try:
            import matplotlib

            matplotlib.use("TkAgg")
            from matplotlib import pyplot

            self._figure = pyplot.figure(figsize=(11, 8))
        except Exception as error:
            raise TcpGameError(f"cannot open a graph window: {error}") from error
        self._pyplot = pyplot
        self._renderer = renderer
        self._queue: queue.SimpleQueue[MatchRecord] = queue.SimpleQueue()
        self._records: list[MatchRecord] = []

    def on_record(self, record: MatchRecord) -> None:
        """Queues one record; safe to call from the session thread."""
        self._queue.put(record)

    def follow(self, is_running: Callable[[], bool]) -> None:
        """Redraws while the match runs and the window is open."""
        self._redraw()
        self._pyplot.show(block=False)
        while is_running() and self._is_open():
            if not self._queue.empty():
                self._redraw()
            self._pyplot.pause(K_REFRESH_SECONDS)

    def wait_until_closed(self) -> None:
        """Keeps the finished graph on screen until the user closes it."""
        if self._is_open():
            self._redraw()
            self._pyplot.show()

    def _is_open(self) -> bool:
        """Returns whether the user has not closed the window."""
        return bool(self._pyplot.fignum_exists(self._figure.number))

    def _redraw(self) -> None:
        """Takes the queued records and draws the newest rows."""
        while not self._queue.empty():
            self._records.append(self._queue.get())
        self._renderer.draw(build_timeline(self._records), self._figure, K_WINDOW_ROWS)
        self._figure.canvas.draw_idle()
