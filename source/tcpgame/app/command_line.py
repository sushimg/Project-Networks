# command_line.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Parses ``tcpgame serve`` and ``tcpgame connect``."""

from __future__ import annotations

import argparse
import math
from collections.abc import Sequence
from pathlib import Path

from tcpgame.app.options import Options
from tcpgame.protocol import K_FIELD_LIMIT, Side

K_DEFAULT_HOST = "127.0.0.1"
K_DEFAULT_PORT = 5000
K_DEFAULT_TIME_LIMIT = 60.0
K_DEFAULT_WAIT = 10.0


def parse_options(arguments: Sequence[str] | None = None) -> Options:
    """Returns the options of ``arguments``; a wrong line prints the usage and exits."""
    parser = _build_parser()
    values = parser.parse_args(arguments)
    side = Side.SERVER if values.command == "serve" else Side.CLIENT
    lowest_port = 0 if side is Side.SERVER else 1
    if not lowest_port <= values.port <= 65535:
        parser.error(f"--port must be from {lowest_port} to 65535")
    time_limit = getattr(values, "time_limit", K_DEFAULT_TIME_LIMIT)
    wait = getattr(values, "wait", K_DEFAULT_WAIT)
    if not 0 < time_limit <= K_FIELD_LIMIT:
        parser.error("--time-limit must be a positive number of seconds")
    if not (math.isfinite(wait) and wait >= 0):
        parser.error("--wait must be zero or more seconds")
    if values.max_length is not None:
        if not 1 <= values.max_length <= K_FIELD_LIMIT:
            parser.error("--max-length must be a positive whole number")
        if values.player != "machine" or not values.no_pretend:
            parser.error("--max-length needs --player machine and --no-pretend")
    return Options(
        side=side,
        host=values.host,
        port=values.port,
        is_machine=values.player == "machine",
        sets_traps=not values.no_traps,
        pretends=not values.no_pretend,
        longest_length=values.max_length,
        seed=values.seed,
        graph_path=values.graph or Path("out") / f"game-{side.value}.png",
        log_path=values.log or Path("out") / f"match-{side.value}.log",
        shows_graph=values.show_graph,
        is_verbose=values.verbose,
        time_limit_seconds=time_limit,
        wait_seconds=wait,
    )


def _build_parser() -> argparse.ArgumentParser:
    """Returns the parser of the two commands and their shared switches."""
    shared = argparse.ArgumentParser(add_help=False)
    shared.add_argument("--host", default=K_DEFAULT_HOST, help="address (default %(default)s)")
    shared.add_argument("--port", type=int, default=K_DEFAULT_PORT, help="default %(default)s")
    shared.add_argument("--player", choices=("human", "machine"), default="human")
    shared.add_argument(
        "--no-traps", action="store_true", help="machine sends no impossible packet"
    )
    shared.add_argument("--no-pretend", action="store_true", help="machine pretends no loss")
    shared.add_argument(
        "--max-length",
        type=int,
        help="demo machine: longest packet; it sends min(this, free window), rwnd stays 100",
    )
    shared.add_argument("--seed", type=int, help="make the machine's moves repeatable")
    shared.add_argument("--graph", type=Path, help="PNG file (default out/game-<side>.png)")
    shared.add_argument("--log", type=Path, help="log file (default out/match-<side>.log)")
    shared.add_argument("--show-graph", action="store_true", help="open a live graph window")
    shared.add_argument("--verbose", action="store_true", help="print debug messages")

    parser = argparse.ArgumentParser(
        prog="tcpgame", description="Turn-based game over a simplified TCP-like protocol."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    serve = commands.add_parser("serve", parents=[shared], help="wait for the other program")
    serve.add_argument(
        "--time-limit",
        type=float,
        default=K_DEFAULT_TIME_LIMIT,
        help="seconds to answer (default %(default)g)",
    )
    connect = commands.add_parser("connect", parents=[shared], help="join a waiting program")
    connect.add_argument(
        "--wait",
        type=float,
        default=K_DEFAULT_WAIT,
        help="seconds to keep trying (default %(default)g)",
    )
    return parser
