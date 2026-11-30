# clock.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares the source of time."""

from __future__ import annotations

from typing import Protocol


class Clock(Protocol):
    """Reads a monotonic clock."""

    def now(self) -> float:
        """Returns seconds since an arbitrary fixed point; never decreases."""
        ...
