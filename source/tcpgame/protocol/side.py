# side.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Names the two ends of the connection."""

from __future__ import annotations

from enum import Enum


class Side(Enum):
    """Identifies one of the two programs by its socket role."""

    SERVER = "server"
    CLIENT = "client"

    @property
    def peer(self) -> Side:
        """Returns the other side."""
        return Side.CLIENT if self is Side.SERVER else Side.SERVER
