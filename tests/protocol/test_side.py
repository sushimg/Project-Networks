# test_side.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Checks the promises of Side."""

from __future__ import annotations

import pytest

from tcpgame.protocol import Side


@pytest.mark.small
@pytest.mark.parametrize(("side", "peer"), [(Side.SERVER, Side.CLIENT), (Side.CLIENT, Side.SERVER)])
def test_peer_is_the_other_side(side: Side, peer: Side) -> None:
    """Checks that each side names the other."""
    assert side.peer is peer
