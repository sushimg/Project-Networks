# Game rules: turns, ERROR, scoring, rwnd = 0

**Status:** Open — contracts built, area not started
**About:** The deterministic referee that turns events into state and score.
**Modules:** source/tcpgame/game
**Owner:** unclaimed

## Problem

The game adds turns, the ERROR notification, three missed-error scenarios, cancellation, a
response penalty and the zero window question on top of the protocol. Both programs must reach the
same score from the same events. Demo cases 4, 5 and 6 test this part.

## Decision

The referee is a pure function of state and event, with no clock, socket or console. Time reaches
it only as a `ResponseTimedOut` event. State is immutable, so cancelling means building the state
from a shorter history. The referee depends on `PacketValidator` and `ConnectionAnalyzer`, never
on their implementations.

## Design

### What you implement

`Referee` (`source/tcpgame/game/referee.py`): `initial_state`, `permits`, `apply`. Until PROTOCOL
lands, use `ScriptedValidator` and `ScriptedAnalyzer` from `tests/support/`.

### Turns

- The client moves first: `obliged = CLIENT`, `may_act = {CLIENT}`.
- After a packet from S, the peer R is obliged and alone may act.
- Exception: R is blocked (`is_blocked`) and S is not. Then `obliged = S` and
  `may_act = {S, R}`: S must send a window update, R may only declare ERROR or send a probe. This
  is the one case where a side sends two packets in a row.

### rwnd = 0

The side that closed the window carries the response penalty, because the blocked side has no data
it is allowed to send; in TCP the receiver's window update is what restarts the flow. The blocked
side may still send a one byte probe (legal TCP) or ERROR. The same rule covers a window that is
full of unacknowledged data. Write this reasoning into the report.

### ERROR and scoring

The referee records the index of the first impossible packet (`suspect_index`) and tells nobody.
Later packets are recorded but cannot become a second suspect.

| Event | Condition | Ruling | Points | Then |
| --- | --- | --- | --- | --- |
| ERROR by X | no suspect | `WRONG_ERROR` | X -1 | Turn unchanged; X sends a packet |
| ERROR by X | suspect is the peer's | `ERROR_CAUGHT` | X +1 | Cancel from the suspect |
| ERROR by X | suspect is X's, peer has replied | `ERROR_REPORTED` | X +1 | Cancel from the suspect |
| ERROR by X | suspect is X's, no reply yet | not permitted | | |
| Packet by X | suspect is X's, peer has replied | `ERROR_UNNOTICED` | both -1 | Cancel from the suspect, this packet included |
| Timeout of X | X is obliged | `TIMEOUT` | X -1 | Turn unchanged |

After a cancellation the history is cut before the suspect and the suspect's sender moves again
from that state. `Ruling.cancelled` lists what was removed, for the screen and the graph.

"Not permitted" matters: without it a side that closes the window with an impossible packet could
report itself before the peer had any chance to catch it.

### Ending

`MatchEnded` sets `is_over`; nothing is permitted afterwards.

### Done when

- Each row of the table has a test, with the sides swapped by parametrisation.
- Scenario 1 with the numbers of the slides (rwnd 50 after receiving 20 bytes) is a test.
- Applying the same event list twice gives equal states.
- The zero window turn exception and its penalty are tested.

### Your report section

"rwnd = 0" and "Scoring" (how points are decided).

## Phases

| Id | Phase | State |
| --- | --- | --- |
| G1 | Turns, packets and the zero window exception | planned |
| G2 | ERROR, scoring and cancellation | planned |

## Open questions

Questions 3, 4, 7 and 8 of [the questions to the instructor](../INTEGRATION/QUESTIONS_TO_HOCA.md).
