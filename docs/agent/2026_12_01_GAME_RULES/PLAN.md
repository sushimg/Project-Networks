# Plan: GAME_RULES

**Status:** Open — not started
**Implements:** GAME_RULES#G1, GAME_RULES#G2

## G1: Turns, packets and the zero window exception

1. Add small tests through the `Referee` interface for the initial client turn, normal turn changes, and ended matches.
2. Add tests for timeout eligibility and its point penalty, including swapped sides.
3. Add tests for a blocked receiver, the zero window probe, a full window without a probe, and both sides blocked.
4. Implement the turn and packet rules with immutable state and the scripted protocol doubles.
5. Add the lecture-slide scenario 1 packet values and check that cancellation resumes from the third packet's sender.

## G2: ERROR, scoring and cancellation

1. Add tests for a caught impossible packet and a wrong ERROR, with both sides as sender.
2. Add tests for reporting an own missed packet, an unnoticed packet, both refusal rules, and the error-barred state.
3. Check that cancellation returns the removed transmissions and restores the turn from the suspect's prior state.
4. Check deterministic replay by applying the same event sequence to the same initial state twice.
5. Implement the scoring and cancellation rules, then update the topic phases, backlog and changelog when the checks pass.

## Files

- `source/tcpgame/game/`: concrete referee implementation; preserve reviewer-owned interfaces.
- `tests/game/`: referee behavior tests, with one promise per test and side-swapped cases parameterized.
- `docs/design/GAME_RULES/README.md`: record the final decisions and phase states.
- `docs/BACKLOG.md` and `docs/reference/CHANGELOG.md`: close B-3 and B-4 with the completed work.

## Questions before implementation

- `source/tcpgame/game/referee.py` currently defines the reviewer-owned `Referee` protocol, while the GAME_RULES design names that path for the implementation. Ask the reviewer to approve a separate concrete class/module and its import boundary; do not replace or extend the shared protocol on this topic's own.
- Until the instructor answers questions 3, 4, 7 and 8, follow the assumptions recorded in the GAME_RULES design.
