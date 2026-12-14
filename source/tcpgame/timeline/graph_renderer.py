# graph_renderer.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Draws a timeline like the segment diagrams of the lectures."""

from __future__ import annotations

import math
import os
import threading
from pathlib import Path
from typing import TYPE_CHECKING, Literal, final

from tcpgame.protocol import Side
from tcpgame.timeline.arrow import Arrow, ArrowKind
from tcpgame.timeline.timeline import Timeline

if TYPE_CHECKING:
    from matplotlib.axes import Axes
    from matplotlib.figure import Figure

K_SAVED_ROWS = 300
"""Most rows one saved picture holds; older ones are left out."""
K_ROW_INCHES = 0.6
K_WIDTH_INCHES = 12.0
K_TALLEST_PIXELS = 30000
K_DOTS_PER_INCH = 110
K_SLANT_ROWS = 0.7

_X = {Side.CLIENT: 0.0, Side.SERVER: 1.0}
_PACKET_COLOUR = "#1f5fbf"
_RETRANSMISSION_COLOUR = "#d9720c"
_DUPLICATE_COLOUR = "#7b3fb3"
_ERROR_COLOUR = "#c0262d"
_CANCELLED_COLOUR = "#9a9a9a"
_LineStyle = Literal["-", "--"]
_LEGEND: tuple[tuple[str, str, _LineStyle], ...] = (
    ("packet", _PACKET_COLOUR, "-"),
    ("retransmission", _RETRANSMISSION_COLOUR, "-"),
    ("duplicate ack", _DUPLICATE_COLOUR, "-"),
    ("ERROR / timeout", _ERROR_COLOUR, "-"),
    ("cancelled", _CANCELLED_COLOUR, "--"),
)
_DRAWING_LOCK = threading.Lock()


@final
class GraphRenderer:
    """Draws into a Matplotlib figure, or saves one as PNG."""

    def __init__(self) -> None:
        """Loads Matplotlib now, before any thread of the program blocks on input."""
        from matplotlib.figure import Figure
        from matplotlib.lines import Line2D

        self._figure_type = Figure
        self._line_type = Line2D

    def save(self, timeline: Timeline, path: Path) -> None:
        """Writes the newest rows of ``timeline`` as a PNG, replacing the file at once.

        Raises:
            OSError: the file cannot be written.
        """
        rows = min(len(timeline.arrows), K_SAVED_ROWS)
        height = 2.5 + K_ROW_INCHES * max(rows, 4)
        dots = min(K_DOTS_PER_INCH, int(K_TALLEST_PIXELS / height))
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_name(f"{path.name}.{os.getpid()}.tmp")
        with _DRAWING_LOCK:
            figure = self._figure_type(figsize=(K_WIDTH_INCHES, height))
            self._draw(timeline, figure, K_SAVED_ROWS)
            figure.savefig(temporary, format="png", dpi=dots, bbox_inches="tight")
        os.replace(temporary, path)

    def draw(self, timeline: Timeline, figure: Figure, last_rows: int) -> None:
        """Replaces the content of ``figure`` with the newest ``last_rows`` rows."""
        with _DRAWING_LOCK:
            self._draw(timeline, figure, last_rows)

    def _draw(self, timeline: Timeline, figure: Figure, last_rows: int) -> None:
        """Draws the lines, the rows and the notes; the caller holds the lock."""
        figure.clear()
        first = max(0, len(timeline.arrows) - last_rows)
        shown = timeline.arrows[first:]
        bottom = first + max(len(shown), 4) + 0.3
        axes = figure.add_subplot(1, 1, 1)
        axes.set_xlim(-0.12, 1.75)
        axes.set_ylim(bottom, first - 0.9)
        axes.axis("off")
        for side, x in _X.items():
            axes.plot([x, x], [first - 0.3, bottom], color="black", linewidth=1.4)
            name = "Client (A)" if side is Side.CLIENT else "Server (B)"
            axes.text(x, first - 0.45, name, ha="center", va="bottom", fontsize=13, weight="bold")
        for arrow in shown:
            self._draw_arrow(axes, arrow)
        for note in timeline.notes:
            if note.row >= first:
                axes.text(1.06, note.row + 0.4, note.text, va="center", fontsize=9)
        score = timeline.score
        left_out = f" ({first} earlier rows left out)" if first else ""
        axes.set_title(
            f"Packet timeline, score server {score.server} : {score.client} client{left_out}"
        )
        handles = [
            self._line_type([], [], color=colour, linestyle=style, label=label)
            for label, colour, style in _LEGEND
        ]
        axes.legend(handles=handles, loc="lower right", fontsize=9, frameon=True)

    def _draw_arrow(self, axes: Axes, arrow: Arrow) -> None:
        """Draws one row: a slanted arrow, or a mark on the sender's line."""
        start = _X[arrow.sender]
        if arrow.kind in (ArrowKind.TIMEOUT, ArrowKind.END):
            colour = _ERROR_COLOUR if arrow.kind is ArrowKind.TIMEOUT else "black"
            axes.plot([start], [arrow.row + 0.35], marker="X", markersize=10, color=colour)
            side_of_line = "left" if arrow.sender is Side.CLIENT else "right"
            offset = 0.03 if arrow.sender is Side.CLIENT else -0.03
            axes.text(
                start + offset,
                arrow.row + 0.35,
                arrow.label,
                ha=side_of_line,
                va="center",
                fontsize=9,
                color=colour,
            )
            return
        end = _X[arrow.sender.peer]
        colour, style = self._look(arrow)
        axes.annotate(
            "",
            xy=(end, arrow.row + K_SLANT_ROWS),
            xytext=(start, arrow.row),
            arrowprops={"arrowstyle": "-|>", "color": colour, "linestyle": style, "lw": 1.6},
        )
        rise = K_SLANT_ROWS if arrow.sender is Side.CLIENT else -K_SLANT_ROWS
        axes.text(
            0.5,
            arrow.row + K_SLANT_ROWS / 2 - 0.04,
            arrow.label,
            ha="center",
            va="bottom",
            fontsize=9.5,
            color=colour,
            rotation=math.degrees(math.atan2(rise, 1.0)),
            rotation_mode="anchor",
            transform_rotates_text=True,
        )

    def _look(self, arrow: Arrow) -> tuple[str, _LineStyle]:
        """Returns the colour and line style of an arrow; cancelled outranks the rest."""
        if arrow.is_cancelled:
            return _CANCELLED_COLOUR, "--"
        if arrow.kind is ArrowKind.ERROR:
            return _ERROR_COLOUR, "-"
        if arrow.is_retransmission:
            return _RETRANSMISSION_COLOUR, "-"
        if arrow.is_duplicate_ack:
            return _DUPLICATE_COLOUR, "-"
        return _PACKET_COLOUR, "-"
