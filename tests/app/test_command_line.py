# test_command_line.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Checks the command line."""

from __future__ import annotations

from pathlib import Path

import pytest

from tcpgame.app import parse_options
from tcpgame.protocol import Side


@pytest.mark.small
def test_serve_has_the_documented_defaults() -> None:
    """Checks host, port, player, time limit and the output files."""
    options = parse_options(["serve"])

    assert (options.side, options.host, options.port) == (Side.SERVER, "127.0.0.1", 5000)
    assert (options.is_machine, options.sets_traps, options.pretends) == (False, True, True)
    assert options.time_limit_seconds == 60
    assert options.graph_path == Path("out/game-server.png")


@pytest.mark.small
def test_connect_takes_the_machine_switches() -> None:
    """Checks the demo setting of auto mode."""
    options = parse_options(
        ["connect", "--player", "machine", "--no-traps", "--no-pretend", "--seed", "3"]
    )

    assert options.side is Side.CLIENT
    assert (options.is_machine, options.sets_traps, options.pretends, options.seed) == (
        True,
        False,
        False,
        3,
    )


@pytest.mark.small
def test_the_demo_machine_takes_its_longest_packet() -> None:
    """Checks the setting the instructor gives at the slot."""
    options = parse_options(
        ["serve", "--player", "machine", "--no-traps", "--no-pretend", "--max-length", "15"]
    )

    assert options.longest_length == 15
    assert parse_options(["serve"]).longest_length is None


@pytest.mark.small
@pytest.mark.parametrize(
    "arguments",
    [
        ["serve", "--max-length", "10"],
        ["serve", "--player", "machine", "--max-length", "10"],
        ["serve", "--player", "machine", "--no-pretend", "--max-length", "0"],
        ["serve", "--player", "machine", "--no-pretend", "--max-length", "-3"],
        ["serve", "--player", "machine", "--no-pretend", "--max-length", "ten"],
    ],
)
def test_a_longest_packet_needs_the_machine_without_pretending(arguments: list[str]) -> None:
    """Checks that a setting the machine would ignore is refused, not dropped."""
    with pytest.raises(SystemExit):
        parse_options(arguments)


@pytest.mark.small
@pytest.mark.parametrize(
    "arguments",
    [
        [],
        ["serve", "--port", "70000"],
        ["connect", "--port", "0"],
        ["serve", "--time-limit", "0"],
        ["serve", "--time-limit", "nan"],
        ["serve", "--time-limit", "1e12"],
        ["connect", "--wait", "-1"],
        ["connect", "--time-limit", "5"],
        ["serve", "--player", "robot"],
    ],
)
def test_a_wrong_line_exits_with_the_usage(arguments: list[str]) -> None:
    """Checks that nothing starts on bad arguments."""
    with pytest.raises(SystemExit):
        parse_options(arguments)
