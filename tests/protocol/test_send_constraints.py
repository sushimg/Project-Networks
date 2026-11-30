# test_send_constraints.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Checks the window minimum of SendConstraints."""

from __future__ import annotations

import pytest

from tcpgame.protocol import SendConstraints

# The side acknowledged 0 last; two 20 byte packets have arrived since.
K_CONSTRAINTS = SendConstraints(
    next_seq=0,
    ack_choices=(0, 20, 40),
    last_rwnd=100,
    max_length=100,
    is_blocked=False,
)


@pytest.mark.small
@pytest.mark.parametrize(("ack", "minimum"), [(0, 100), (20, 80), (40, 60)])
def test_min_rwnd_shrinks_only_by_newly_acknowledged_data(ack: int, minimum: int) -> None:
    """Checks that discarded data never lets the window close."""
    assert K_CONSTRAINTS.min_rwnd(ack) == minimum
