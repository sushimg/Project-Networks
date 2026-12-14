# timeline_builder.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Lays out match records as arrows and notes."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace

from tcpgame.game import ErrorDeclared, PacketSent, ResponseTimedOut, Ruling, RulingKind, Score
from tcpgame.ports import MatchRecord
from tcpgame.protocol import Packet, Side
from tcpgame.timeline.arrow import Arrow, ArrowKind
from tcpgame.timeline.timeline import Note, Timeline

_NOTE_TEXTS = {
    RulingKind.ERROR_CAUGHT: "ERROR was right",
    RulingKind.ERROR_REPORTED: "sender reported its own",
    RulingKind.ERROR_UNNOTICED: "nobody noticed",
    RulingKind.WRONG_ERROR: "wrong ERROR",
    RulingKind.TIMEOUT: "too late",
}


def build_timeline(records: Sequence[MatchRecord]) -> Timeline:
    """Returns one row per record; cancelled packets are marked on their earlier rows."""
    arrows: list[Arrow] = []
    notes: list[Note] = []
    in_force: list[tuple[int, Side, Packet]] = []
    score = Score()
    for row, record in enumerate(records):
        event = record.event
        if isinstance(event, PacketSent):
            arrows.append(_packet_arrow(row, record.index, event, in_force))
            in_force.append((row, event.side, event.packet))
        elif isinstance(event, ErrorDeclared):
            arrows.append(Arrow(row, event.side, ArrowKind.ERROR, f"#{record.index}  ERROR"))
        elif isinstance(event, ResponseTimedOut):
            arrows.append(Arrow(row, event.side, ArrowKind.TIMEOUT, f"#{record.index}  TIMEOUT"))
        else:
            label = f"#{record.index}  {event.side.value} ends the match"
            arrows.append(Arrow(row, event.side, ArrowKind.END, label))
        score = record.state.score
        for ruling in record.rulings:
            _cancel(arrows, in_force, len(ruling.cancelled))
            notes.append(Note(row, _note_text(ruling, score)))
    return Timeline(tuple(arrows), tuple(notes), score)


def _packet_arrow(
    row: int,
    index: int,
    event: PacketSent,
    in_force: Sequence[tuple[int, Side, Packet]],
) -> Arrow:
    """Returns the arrow of a packet, marked when it resends data or repeats an ack."""
    packet = event.packet
    own = [item for _, side, item in in_force if side is event.side]
    peer_sent = max(
        (item.seq + item.length for _, side, item in in_force if side is not event.side),
        default=0,
    )
    label = f"#{index}  seq={packet.seq} ack={packet.ack} rwnd={packet.rwnd} len={packet.length}"
    return Arrow(
        row,
        event.side,
        ArrowKind.PACKET,
        label,
        is_retransmission=any(packet.seq < item.seq + item.length for item in own),
        is_duplicate_ack=bool(own) and packet.ack == own[-1].ack and packet.ack < peer_sent,
    )


def _cancel(arrows: list[Arrow], in_force: list[tuple[int, Side, Packet]], count: int) -> None:
    """Marks the newest ``count`` packets in force as cancelled."""
    for _ in range(min(count, len(in_force))):
        row = in_force.pop()[0]
        arrows[row] = replace(arrows[row], is_cancelled=True)


def _note_text(ruling: Ruling, score: Score) -> str:
    """Returns the ruling, its points and the new score on two lines."""
    points = ", ".join(f"{side.value} {delta:+d}" for side, delta in ruling.points)
    return (
        f"{_NOTE_TEXTS[ruling.kind]}: {points}\nscore server {score.server} : {score.client} client"
    )
