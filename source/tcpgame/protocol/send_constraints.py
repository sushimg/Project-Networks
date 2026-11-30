# send_constraints.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Declares what a side may legally send next."""

from __future__ import annotations

from dataclasses import dataclass
from typing import final


@final
@dataclass(frozen=True, slots=True)
class SendConstraints:
    """Holds the legal values of a side's next packet, derived from the history."""

    next_seq: int
    ack_choices: tuple[int, ...]
    last_rwnd: int
    """The window the side advertised last."""
    max_length: int
    """Largest legal length; 0 when nothing can be sent."""
    is_blocked: bool
    """True when no new data fits into the peer's advertised window."""

    def min_rwnd(self, ack: int) -> int:
        """Returns the smallest legal window of a packet that acknowledges ``ack``.

        Only data the packet newly acknowledges fills the buffer; ``ack_choices[0]`` is the
        previous ack.
        """
        accepted = max(0, ack - self.ack_choices[0])
        return max(0, self.last_rwnd - accepted)
