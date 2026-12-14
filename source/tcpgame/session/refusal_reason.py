# refusal_reason.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Words why a player's event was not accepted, from what both players can see."""

from __future__ import annotations

from tcpgame.game import ErrorDeclared, GameEvent, MatchState


def explain_refusal(state: MatchState, event: GameEvent) -> str:
    """Returns one line saying why ``event`` may not happen now; never judges a packet."""
    public = state.public
    if public.is_over:
        return "the match is over"
    if event.side not in public.may_act:
        return "it is not your turn"
    if isinstance(event, ErrorDeclared):
        if public.history and public.history[-1].sender is event.side:
            return "you cannot declare ERROR on your own last packet"
        if state.error_barred is event.side:
            return "your last ERROR was wrong; send a packet first"
    return "that is not permitted now"
