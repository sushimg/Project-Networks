# test_state_digest.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Checks the promises of digest_state."""

from __future__ import annotations

from dataclasses import replace

import pytest

from tcpgame.game import MatchState, PublicState, Score
from tcpgame.protocol import Side
from tcpgame.session import digest_state


def _state(may_act: frozenset[Side]) -> MatchState:
    """Builds an empty state."""
    return MatchState(PublicState((), Score(), Side.CLIENT, may_act))


@pytest.mark.small
def test_digest_ignores_the_order_a_set_was_built_in() -> None:
    """Checks a state with both sides allowed to act."""
    first = _state(frozenset([Side.CLIENT, Side.SERVER]))
    second = _state(frozenset([Side.SERVER, Side.CLIENT]))

    assert digest_state(first) == digest_state(second)


@pytest.mark.small
def test_digest_changes_with_hidden_state() -> None:
    """Checks that the referee's knowledge is covered too."""
    state = _state(frozenset([Side.CLIENT]))

    assert digest_state(state) != digest_state(replace(state, suspect_index=0))
    assert digest_state(state) != digest_state(replace(state, error_barred=Side.CLIENT))
    assert len(digest_state(state)) == 64
