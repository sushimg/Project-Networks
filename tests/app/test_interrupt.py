# test_interrupt.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Checks what Ctrl+C does."""

from __future__ import annotations

import signal

import pytest

from tcpgame.app.interrupt import ending_on_interrupt


@pytest.mark.small
def test_first_interrupt_asks_to_end_and_the_second_stops() -> None:
    """Checks both presses and that the old handler comes back."""
    before = signal.getsignal(signal.SIGINT)
    requests: list[str] = []

    with ending_on_interrupt(lambda: requests.append("end")):
        signal.raise_signal(signal.SIGINT)
        with pytest.raises(KeyboardInterrupt):
            signal.raise_signal(signal.SIGINT)

    assert requests == ["end"]
    assert signal.getsignal(signal.SIGINT) is before
