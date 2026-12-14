# interrupt.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Turns the first Ctrl+C into a proper ending and the second into a stop."""

from __future__ import annotations

import signal
from collections.abc import Callable, Iterator
from contextlib import contextmanager


@contextmanager
def ending_on_interrupt(on_first: Callable[[], None]) -> Iterator[None]:
    """Calls ``on_first`` on Ctrl+C while the block runs; a second Ctrl+C interrupts."""
    requests = 0

    def handle(signal_number: int, frame: object) -> None:
        nonlocal requests
        requests += 1
        if requests > 1:
            raise KeyboardInterrupt
        on_first()

    previous = signal.signal(signal.SIGINT, handle)
    try:
        yield
    finally:
        signal.signal(signal.SIGINT, previous)
