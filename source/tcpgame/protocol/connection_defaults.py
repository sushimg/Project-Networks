# connection_defaults.py
# Project Networks - https://github.com/sushimg/Project-Networks
# Copyright (c) 2026-present Mustafa Garip
# Licensed under the MIT License.
# See LICENSE in the repository root.
"""Holds the starting values and limits of a connection."""

from __future__ import annotations

K_INITIAL_RWND = 100
"""The window each side advertises before its first packet."""

K_DUPLICATES_BEFORE_RETRANSMIT = 3
"""Repeats of one ack that make a sender go back to it."""

K_FIELD_LIMIT = 2**32
"""Largest magnitude of a packet value that a program reads; TCP fields hold 32 bits."""
