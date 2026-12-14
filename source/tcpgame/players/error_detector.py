# error_detector.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Decides whether a side should declare ERROR on the packets in force."""

from __future__ import annotations

from typing import final

from tcpgame.protocol import PacketValidator, Side, Transmission


@final
class ErrorDetector:
    """Finds the first impossible packet; remembers the prefix already proven possible."""

    def __init__(self, validator: PacketValidator) -> None:
        """Keeps the validator that judges each packet."""
        self._validator = validator
        self._clean: tuple[Transmission, ...] = ()

    def should_declare(self, history: tuple[Transmission, ...], side: Side) -> bool:
        """Returns whether ``side`` wins a point by declaring ERROR now."""
        if not history or history[-1].sender is side:
            return False
        suspect_index = self._first_impossible(history)
        if suspect_index is None:
            return False
        suspect = history[suspect_index]
        if suspect.sender is not side:
            return True
        return any(item.sender is not side for item in history[suspect_index + 1 :])

    def _first_impossible(self, history: tuple[Transmission, ...]) -> int | None:
        """Returns the index of the first impossible packet, or None."""
        start = len(self._clean) if history[: len(self._clean)] == self._clean else 0
        for index in range(start, len(history)):
            if self._validator.violations(history[:index], history[index]):
                self._clean = history[:index]
                return index
        self._clean = history
        return None
