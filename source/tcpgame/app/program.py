# program.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Composes one side of a match and runs it: the only place that names concrete classes."""

from __future__ import annotations

import logging
import random
import socket
import sys
import threading
from typing import final

from tcpgame.app.console_output import ConsoleOutput
from tcpgame.app.interrupt import ending_on_interrupt
from tcpgame.app.options import Options
from tcpgame.app.system_clock import SystemClock
from tcpgame.console import (
    HumanPlayer,
    LineReader,
    MatchLog,
    RecordFormatter,
    Screen,
)
from tcpgame.game import RulesReferee
from tcpgame.net import MessageCodec, TcpPeerLink, accept_one, connect, listen
from tcpgame.players import CappedPacketBuilder, MachinePlayer, PacketBuilder, PacketSource
from tcpgame.ports import MatchObserver, Player
from tcpgame.protocol import (
    HistoryConnectionAnalyzer,
    RuleBasedValidator,
    Side,
    TcpGameError,
)
from tcpgame.session import ClientSession, MatchSession, ServerSession, SessionEnd
from tcpgame.timeline import GraphRenderer, GraphWriter, LiveWindow

K_LOGGER = logging.getLogger("tcpgame.app")


@final
class Program:
    """Runs one match from the connection to the final score."""

    def __init__(self, options: Options, output: ConsoleOutput) -> None:
        """Keeps what was asked and where to write."""
        self._options = options
        self._output = output

    def run(self) -> int:
        """Plays the match and returns 0 when a player ended it, else 1.

        Raises:
            TcpGameError: the connection cannot be opened.
        """
        options = self._options
        analyzer = HistoryConnectionAnalyzer()
        validator = RuleBasedValidator(analyzer)
        referee = RulesReferee(validator, analyzer)
        formatter = RecordFormatter(validator)
        screen = Screen(self._output, formatter, options.side)
        # Matplotlib is loaded here, before any thread blocks on the keyboard.
        renderer = GraphRenderer()
        window = self._open_window(renderer)
        link = TcpPeerLink(self._open_socket(), MessageCodec())
        graph = GraphWriter(options.graph_path, renderer)
        log = MatchLog(options.log_path, formatter)
        observers: list[MatchObserver] = [screen, log, graph]
        if window is not None:
            observers.append(window)

        session: MatchSession
        human: HumanPlayer | None = None
        player: Player
        if options.is_machine:
            generator = random.Random(options.seed)
            player = MachinePlayer(
                analyzer,
                validator,
                generator,
                self._packet_source(generator),
                options.sets_traps,
            )
        else:
            human = HumanPlayer(self._output, formatter, lambda: session.end_match())
            player = human
            observers.insert(0, human)
        if options.side is Side.SERVER:
            session = ServerSession(
                referee,
                link,
                player,
                SystemClock(),
                options.time_limit_seconds,
                observers,
                screen.on_refused,
            )
        else:
            session = ClientSession(
                referee,
                link,
                player,
                SystemClock(),
                observers,
                screen.on_refused,
                screen.on_time_limit,
            )

        self._greet()
        if options.side is Side.SERVER:
            screen.on_time_limit(options.time_limit_seconds)
        try:
            with ending_on_interrupt(session.end_match):
                if human is not None:
                    keyboard = LineReader(
                        sys.stdin.fileno(), human.handle_line, human.handle_end_of_input
                    )
                    keyboard.start()
                end = self._run_session(session, window)
        finally:
            link.close()
            graph.close()
            log.close()
        screen.show_end(end.reason, session.state.public)
        self._output(f"Graph: {options.graph_path}   Log: {options.log_path}")
        if window is not None:
            self._output("Close the graph window to exit.")
            window.wait_until_closed()
        return 0 if end.is_completed else 1

    def _greet(self) -> None:
        """Says which side and player this program is."""
        options = self._options
        who = "the machine plays" if options.is_machine else "you play"
        self._output(f"Connected. This program is the {options.side.value}; {who} it.")
        if options.is_machine:
            traps = "on" if options.sets_traps else "off"
            pretend = "on" if options.pretends else "off"
            longest = (
                ""
                if options.longest_length is None
                else f", longest packet {options.longest_length}"
            )
            self._output(
                f"Machine traps {traps}, pretending {pretend}{longest}. Ctrl+C ends the match."
            )
        else:
            self._output("Type help for the commands, quit to end the match.")

    def _packet_source(self, generator: random.Random) -> PacketSource:
        """Returns the demo builder when a longest length was set, else the random one."""
        options = self._options
        if options.longest_length is not None:
            return CappedPacketBuilder(options.longest_length)
        return PacketBuilder(generator, options.pretends)

    def _open_window(self, renderer: GraphRenderer) -> LiveWindow | None:
        """Returns the live window when asked for and possible."""
        if not self._options.shows_graph:
            return None
        try:
            return LiveWindow(renderer)
        except TcpGameError as error:
            K_LOGGER.warning("%s; the graph is still saved to a file", error)
            return None

    def _open_socket(self) -> socket.socket:
        """Waits for the peer or connects to it."""
        options = self._options
        if options.side is Side.CLIENT:
            self._output(f"Connecting to {options.host}:{options.port} ...")
            return connect(options.host, options.port, options.wait_seconds)
        listener = listen(options.host, options.port)
        port = listener.getsockname()[1]
        self._output(f"Waiting for the other program on {options.host}:{port} ...")
        return accept_one(listener)

    def _run_session(self, session: MatchSession, window: LiveWindow | None) -> SessionEnd:
        """Runs the loop here, or beside the window that needs the main thread."""
        if window is None:
            return session.run()
        ends: list[SessionEnd] = []
        worker = threading.Thread(target=lambda: ends.append(session.run()), daemon=True)
        worker.start()
        window.follow(worker.is_alive)
        while worker.is_alive():
            worker.join(0.2)
        if not ends:
            raise TcpGameError("the session stopped unexpectedly")
        return ends[0]
