# violation.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares why a packet is impossible."""

from __future__ import annotations

from dataclasses import dataclass
from typing import final


@final
@dataclass(frozen=True, slots=True)
class Violation:
    """Holds the id of a broken validity rule and its TCP reason."""

    rule_id: str
    reason: str
