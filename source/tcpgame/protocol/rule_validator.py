# rule_validator.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Judges a packet by running every validity rule on the sender's constraints."""

from __future__ import annotations

from collections.abc import Sequence
from typing import final

from tcpgame.protocol.acknowledgment_rule import AcknowledgmentRule
from tcpgame.protocol.connection_analyzer import ConnectionAnalyzer
from tcpgame.protocol.minimum_length_rule import MinimumLengthRule
from tcpgame.protocol.packet_validator import PacketValidator
from tcpgame.protocol.sequence_rule import SequenceRule
from tcpgame.protocol.transmission import Transmission
from tcpgame.protocol.validity_rule import ValidityRule
from tcpgame.protocol.violation import Violation
from tcpgame.protocol.window_limit_rule import WindowLimitRule
from tcpgame.protocol.window_shrink_rule import WindowShrinkRule

K_VALIDITY_RULES: tuple[ValidityRule, ...] = (
    MinimumLengthRule(),
    WindowLimitRule(),
    SequenceRule(),
    AcknowledgmentRule(),
    WindowShrinkRule(),
)
"""Every rule of the game; a new rule is one new class and one new entry."""


@final
class RuleBasedValidator(PacketValidator):
    """Reports every rule a packet breaks."""

    def __init__(
        self,
        analyzer: ConnectionAnalyzer,
        rules: Sequence[ValidityRule] = K_VALIDITY_RULES,
    ) -> None:
        """Keeps the analyzer that computes the constraints and the rules to run."""
        self._analyzer = analyzer
        self._rules = tuple(rules)

    def violations(
        self,
        history: Sequence[Transmission],
        candidate: Transmission,
    ) -> tuple[Violation, ...]:
        """Returns every broken rule; an empty tuple means the packet is possible."""
        constraints = self._analyzer.constraints(history, candidate.sender)
        found = (rule.check(candidate.packet, constraints) for rule in self._rules)
        return tuple(violation for violation in found if violation is not None)
