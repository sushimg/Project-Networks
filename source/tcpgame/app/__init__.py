# __init__.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Composes the program and parses its command line."""

from __future__ import annotations

import logging
import sys
from collections.abc import Sequence

from tcpgame.app.command_line import parse_options
from tcpgame.app.console_output import ConsoleOutput
from tcpgame.app.options import Options
from tcpgame.app.program import Program
from tcpgame.app.system_clock import SystemClock
from tcpgame.protocol import TcpGameError

__all__ = ["ConsoleOutput", "Options", "Program", "SystemClock", "main", "parse_options"]


def main(arguments: Sequence[str] | None = None) -> int:
    """Runs the command line and returns its exit code."""
    options = parse_options(arguments)
    logging.basicConfig(
        level=logging.DEBUG if options.is_verbose else logging.WARNING,
        format="%(levelname)s %(name)s: %(message)s",
    )
    logging.getLogger("matplotlib").setLevel(logging.WARNING)
    logging.getLogger("PIL").setLevel(logging.WARNING)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    output = ConsoleOutput(sys.stdout)
    try:
        return Program(options, output).run()
    except TcpGameError as error:
        output(f"Error: {error}")
        return 1
    except KeyboardInterrupt:
        output("Interrupted.")
        return 130
