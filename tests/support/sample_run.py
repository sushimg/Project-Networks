# sample_run.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Plays one two-player game covering the six graded cases, over real sockets.

Run ``python -m tests.support.sample_run`` to write the report's log and graph to ``out/sample``.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

from tests.support.game_process import K_ROOT, GameProcess

K_TIME_LIMIT = 4
_A, _B = "client", "server"
_PROMPT = r"^(Your move|Window update turn)"


@dataclass(frozen=True, slots=True)
class Step:
    """Holds one typed line; ``None`` as the line means: wait for the time limit."""

    case: str
    side: str
    line: str | None


K_STEPS: tuple[Step, ...] = (
    Step("1 normal exchange", _A, "0 0 100 10"),
    Step("1 normal exchange", _B, "0 10 100 20"),
    Step("1 normal exchange", _A, "10 20 100 10"),
    Step("1 normal exchange", _B, "20 20 100 10"),
    Step("2 three duplicate acks", _A, "20 30 100 10"),
    Step("2 three duplicate acks", _B, "30 20 100 5"),
    Step("2 three duplicate acks", _A, "30 35 100 10"),
    Step("2 three duplicate acks", _B, "35 20 100 5"),
    Step("2 three duplicate acks", _A, "40 40 100 10"),
    Step("2 three duplicate acks", _B, "40 20 100 5"),
    Step("3 Go-Back-N", _A, "20 45 100 10"),
    Step("3 Go-Back-N", _B, "45 30 100 5"),
    Step("3 Go-Back-N", _A, "30 50 100 10"),
    Step("3 Go-Back-N", _B, "50 40 100 5"),
    Step("3 Go-Back-N", _A, "40 55 100 10"),
    Step("3 Go-Back-N", _B, "55 50 100 5"),
    Step("4 flow control: rwnd 0", _A, "50 60 100 100"),
    Step("4 flow control: rwnd 0", _B, "60 150 0 5"),
    Step("4 flow control: B is too slow", _B, None),
    Step("4 flow control: zero window probe", _A, "150 65 100 1"),
    Step("4 flow control: window update", _B, "65 151 50 5"),
    Step("4 flow control: small window respected", _A, "151 70 100 30"),
    Step("4 flow control: small window respected", _B, "70 181 100 5"),
    Step("5 an impossible packet", _A, "181 75 60 10"),
    Step("5 B catches it", _B, "error"),
    Step("5 A sends again", _A, "181 75 100 10"),
    Step("5 a wrong ERROR", _B, "error"),
    Step("5 B sends a proper packet", _B, "75 191 100 5"),
    Step("6 scenario 2: impossible", _A, "999 80 100 10"),
    Step("6 scenario 2: B misses it", _B, "80 191 100 5"),
    Step("6 scenario 2: A reports it", _A, "error"),
    Step("6 scenario 3: impossible", _A, "191 85 100 10"),
    Step("6 scenario 3: B misses it", _B, "80 191 100 5"),
    Step("6 scenario 3: A misses it too", _A, "201 85 100 10"),
    Step("6 the game goes on", _A, "191 80 100 10"),
    Step("6 the game goes on", _B, "80 201 100 5"),
)


def play_sample(folder: Path) -> dict[str, GameProcess]:
    """Plays ``K_STEPS`` with the two programs writing into ``folder`` and returns them."""
    serve = ["serve", "--port", "0", "--time-limit", str(K_TIME_LIMIT), "--graph", "out/game.png"]
    programs = {_B: GameProcess(serve, folder)}
    try:
        port = programs[_B].wait_for(r"on 127\.0\.0\.1:(\d+)")[1]
        programs[_A] = GameProcess(["connect", "--port", port], folder)
        _play_steps(programs)
        programs[_A].type("quit")
        for program in programs.values():
            program.wait_for(r"^Final score")
            program.finish()
    finally:
        for program in programs.values():
            program.stop()
    return programs


def _play_steps(programs: dict[str, GameProcess]) -> None:
    """Types each step once both programs have applied the one before it."""
    for number, step in enumerate(K_STEPS, start=1):
        if step.line is None:
            for program in programs.values():
                program.wait_for(rf"^#{number}  server ran out of time")
            continue
        programs[step.side].wait_for(_PROMPT)
        programs[step.side].type(step.line)
        for program in programs.values():
            program.wait_for(rf"^#{number}  ")


def main() -> int:
    """Plays the game into ``out/sample`` and prints where the files are."""
    folder = K_ROOT / "out" / "sample"
    folder.mkdir(parents=True, exist_ok=True)
    programs = play_sample(folder)
    for side, program in programs.items():
        (folder / "out" / f"screen-{side}.txt").write_text(
            "\n".join(program.output) + "\n", encoding="utf-8"
        )
    print(f"Wrote {folder / 'out'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
