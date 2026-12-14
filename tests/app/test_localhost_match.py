# test_localhost_match.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Plays matches between two real processes over localhost."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest

from tests.support.game_process import GameProcess
from tests.support.sample_run import play_sample


@pytest.fixture
def programs(tmp_path: Path) -> Iterator[list[GameProcess]]:
    """Stops every process a test started."""
    started: list[GameProcess] = []
    yield started
    for program in started:
        program.stop()


def _start(programs: list[GameProcess], folder: Path, *arguments: str) -> GameProcess:
    """Starts one program and remembers it."""
    program = GameProcess(list(arguments), folder)
    programs.append(program)
    return program


@pytest.mark.large
def test_the_sample_game_covers_the_six_cases_with_one_score(tmp_path: Path) -> None:
    """Checks both programs' final score and the files the report needs."""
    played = play_sample(tmp_path)

    for program in played.values():
        assert "Final score  server -2 : 0 client" in program.output
    assert (tmp_path / "out" / "match-client.log").stat().st_size > 0
    assert (tmp_path / "out" / "game.png").read_bytes().startswith(b"\x89PNG")


@pytest.mark.large
def test_a_human_plays_the_machine(programs: list[GameProcess], tmp_path: Path) -> None:
    """Checks auto mode: an answer, a wrong ERROR and quit."""
    server = _start(programs, tmp_path, "serve", "--port", "0", "--player", "machine", "--no-traps")
    port = server.wait_for(r"on 127\.0\.0\.1:(\d+)")[1]
    human = _start(programs, tmp_path, "connect", "--port", port)

    human.wait_for(r"^Your move")
    human.type("nonsense")
    human.wait_for("did not understand")
    human.type("0 0 100 10")
    human.wait_for(r"^#2  server -> client")
    human.wait_for(r"^Your move")
    human.type("error")
    human.wait_for("wrong ERROR")
    human.type("quit")

    assert human.finish() == 0
    assert server.finish() == 0


@pytest.mark.large
def test_a_killed_peer_ends_the_other_program_with_one_line(
    programs: list[GameProcess], tmp_path: Path
) -> None:
    """Checks a disconnect in the middle of a match."""
    server = _start(programs, tmp_path, "serve", "--port", "0")
    port = server.wait_for(r"on 127\.0\.0\.1:(\d+)")[1]
    client = _start(programs, tmp_path, "connect", "--port", port)
    client.wait_for(r"^Your move")

    client.stop()

    server.wait_for(r"^Stopped: (the other program closed|the connection broke)")
    assert server.finish() == 1
    assert not any("Traceback" in line for line in server.output)


@pytest.mark.large
def test_connecting_without_a_server_is_one_error_line(
    programs: list[GameProcess], tmp_path: Path
) -> None:
    """Checks the message and the exit code."""
    client = _start(programs, tmp_path, "connect", "--port", "1", "--wait", "0")

    client.wait_for(r"^Error: cannot connect")
    assert client.finish() == 1
