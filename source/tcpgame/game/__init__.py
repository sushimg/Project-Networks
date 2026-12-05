# __init__.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Holds the match state, its events and the referee interface."""

from __future__ import annotations

from tcpgame.game.game_event import (
    ErrorDeclared,
    GameEvent,
    MatchEnded,
    PacketSent,
    ResponseTimedOut,
)
from tcpgame.game.match_state import MatchState
from tcpgame.game.outcome import Outcome
from tcpgame.game.public_state import PublicState
from tcpgame.game.referee import Referee
from tcpgame.game.rules_referee import RulesReferee
from tcpgame.game.ruling import Ruling, RulingKind
from tcpgame.game.score import Score

__all__ = [
    "ErrorDeclared",
    "GameEvent",
    "MatchEnded",
    "MatchState",
    "Outcome",
    "PacketSent",
    "PublicState",
    "Referee",
    "ResponseTimedOut",
    "RulesReferee",
    "Ruling",
    "RulingKind",
    "Score",
]
