# record_list.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Collects the records of a session."""

from __future__ import annotations

from tcpgame.ports import MatchRecord


class RecordList:
    """Keeps every record in order; a ``MatchObserver``."""

    def __init__(self) -> None:
        """Starts empty."""
        self.records: list[MatchRecord] = []

    def on_record(self, record: MatchRecord) -> None:
        """Keeps ``record``."""
        self.records.append(record)
