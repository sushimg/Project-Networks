# test_score.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Checks the promises of Score."""

from __future__ import annotations

import pytest

from tcpgame.game import Score
from tcpgame.protocol import Side


@pytest.mark.small
@pytest.mark.parametrize(
    ("side", "expected"),
    [(Side.SERVER, Score(server=-1, client=0)), (Side.CLIENT, Score(server=0, client=-1))],
)
def test_add_changes_only_the_named_side(side: Side, expected: Score) -> None:
    """Checks that points reach one side and may go below zero."""
    assert Score().add(side, -1) == expected


@pytest.mark.small
def test_of_reads_the_named_side() -> None:
    """Checks that each side reads its own points."""
    score = Score(server=3, client=5)

    assert (score.of(Side.SERVER), score.of(Side.CLIENT)) == (3, 5)
