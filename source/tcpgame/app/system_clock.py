# system_clock.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Reads the machine's monotonic clock."""

from __future__ import annotations

import time
from typing import final

from tcpgame.ports import Clock


@final
class SystemClock(Clock):
    """A ``Clock`` over ``time.monotonic``."""

    def now(self) -> float:
        """Returns seconds since an arbitrary fixed point."""
        return time.monotonic()
