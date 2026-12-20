# options.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares what one run of the program was asked to do."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import final

from tcpgame.protocol import Side


@final
@dataclass(frozen=True, slots=True)
class Options:
    """Holds the parsed command line; ``side`` is SERVER for serve and CLIENT for connect."""

    side: Side
    host: str
    port: int
    is_machine: bool
    sets_traps: bool
    pretends: bool
    longest_length: int | None
    """The demo machine's longest packet; None for the random machine."""
    seed: int | None
    graph_path: Path
    log_path: Path
    shows_graph: bool
    is_verbose: bool
    time_limit_seconds: float
    wait_seconds: float
