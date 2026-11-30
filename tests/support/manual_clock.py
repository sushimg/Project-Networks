# manual_clock.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Provides a clock a test moves by hand."""

from __future__ import annotations


class ManualClock:
    """Returns the time it was advanced to; a ``Clock``."""

    def __init__(self) -> None:
        """Starts at zero."""
        self._seconds = 0.0

    def now(self) -> float:
        """Returns the current time."""
        return self._seconds

    def advance(self, seconds: float) -> None:
        """Moves time forward."""
        self._seconds += seconds
