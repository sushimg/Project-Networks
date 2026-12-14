# record_formatter.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Words one committed step as lines of plain ASCII text."""

from __future__ import annotations

from typing import final

from tcpgame.game import (
    ErrorDeclared,
    GameEvent,
    PacketSent,
    ResponseTimedOut,
    Ruling,
    RulingKind,
    Score,
)
from tcpgame.ports import MatchRecord
from tcpgame.protocol import PacketValidator, Side, Transmission

_RULING_TEXTS = {
    RulingKind.ERROR_CAUGHT: "ERROR was right: the impossible packet was caught",
    RulingKind.ERROR_REPORTED: "the sender reported its own impossible packet",
    RulingKind.ERROR_UNNOTICED: "nobody noticed the impossible packet",
    RulingKind.WRONG_ERROR: "wrong ERROR: no impossible packet had been sent",
    RulingKind.TIMEOUT: "no answer within the time limit",
}


@final
class RecordFormatter:
    """Describes events and rulings; explains a packet only after it is cancelled."""

    def __init__(self, validator: PacketValidator) -> None:
        """Keeps the validator that words why a cancelled packet was impossible."""
        self._validator = validator

    def record_lines(self, record: MatchRecord) -> list[str]:
        """Returns the event, its rulings and the score after it."""
        lines = [f"#{record.index}  {self._event(record.event)}"]
        for ruling in record.rulings:
            lines.extend(self._ruling(ruling, record.state.history))
        lines.append(f"    score  {self.score(record.state.score)}")
        return lines

    def packet(self, transmission: Transmission) -> str:
        """Returns the direction and the four values."""
        packet = transmission.packet
        return (
            f"{self._direction(transmission.sender)}   seq={packet.seq} ack={packet.ack} "
            f"rwnd={packet.rwnd} len={packet.length}"
        )

    def score(self, score: Score) -> str:
        """Returns both sides' points."""
        return f"server {score.server} : {score.client} client"

    def _direction(self, sender: Side) -> str:
        """Returns who sends to whom."""
        return f"{sender.value} -> {sender.peer.value}"

    def _event(self, event: GameEvent) -> str:
        """Returns one line for the event itself."""
        if isinstance(event, PacketSent):
            return self.packet(Transmission(event.side, event.packet))
        if isinstance(event, ErrorDeclared):
            return f"{self._direction(event.side)}   ERROR"
        if isinstance(event, ResponseTimedOut):
            return f"{event.side.value} ran out of time"
        return f"{event.side.value} ended the match"

    def _ruling(self, ruling: Ruling, history: tuple[Transmission, ...]) -> list[str]:
        """Returns the decision, the points and what was cancelled and why."""
        points = ", ".join(f"{side.value} {delta:+d}" for side, delta in ruling.points)
        lines = [f"    >> {_RULING_TEXTS[ruling.kind]}: {points}"]
        if not ruling.cancelled:
            return lines
        lines.extend(f"    cancelled: {self.packet(item)}" for item in ruling.cancelled)
        # The history left in force is exactly what preceded the impossible packet.
        for violation in self._validator.violations(history, ruling.cancelled[0]):
            lines.append(f"    why impossible: {violation.rule_id}: {violation.reason}")
        return lines
