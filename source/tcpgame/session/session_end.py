# session_end.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares how a session finished."""

from __future__ import annotations

from dataclasses import dataclass
from typing import final


@final
@dataclass(frozen=True, slots=True)
class SessionEnd:
    """Holds whether a player ended the match, and the line that says why it stopped."""

    is_completed: bool
    reason: str
