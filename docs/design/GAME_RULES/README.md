# Game rules: turns, ERROR, scoring, rwnd = 0

**Status:** Shipped — 2026-12-05
**About:** The deterministic referee that turns events into state and score.
**Modules:** source/tcpgame/game
**Owner:** Boran Cem Goksu

## Problem

The game adds turns, the ERROR notification, three missed-error scenarios, cancellation, a
response penalty and the zero window question on top of the protocol. Both programs must reach the
same score from the same events. Demo cases 4, 5 and 6 test this part.

## Decision

The referee is a pure function of state and event, with no clock, socket or console. Time reaches
it only as a `ResponseTimedOut` event. State is immutable, so cancelling means building the state
from a shorter history. The shared `Referee` protocol stays unchanged in `referee.py`; the game
package exports its concrete `RulesReferee` implementation from `rules_referee.py`. The referee
depends on `PacketValidator` and `ConnectionAnalyzer`, never on their implementations.

## Design

### What you implement

`RulesReferee` (`source/tcpgame/game/rules_referee.py`) implements `Referee`
(`source/tcpgame/game/referee.py`): `initial_state`, `permits`, `apply`. Until PROTOCOL lands, use
`ScriptedValidator` and `ScriptedAnalyzer` from `tests/support/`.

### Turns

- The client moves first: `obliged = CLIENT`, `may_act = {CLIENT}`.
- After a packet from S, the peer R is obliged and alone may act.
- Exception: R is blocked (`is_blocked`) and S is not. Then `obliged = S` and
  `may_act = {S, R}`: S must send a window update; R may declare ERROR, or send a one byte probe
  where `max_length` is 1. This is the one case where a side sends two packets in a row.
- Both sides blocked: the normal turn holds, and `max_length` is 1 so the game cannot stall.
- The turn exception follows `is_blocked`. `PacketValidator` checks whether a blocked side's
  packet is a legal one-byte probe when `max_length` is 1, and rejects a probe when `max_length` is 0.

### rwnd = 0

The side that closed the window carries the response penalty, because the blocked side has no data
it is allowed to send; in TCP the receiver's window update is what restarts the flow. The blocked
side may still declare ERROR, and may send a one byte probe (legal TCP) when the advertised rwnd
is 0. A window that is merely full of unacknowledged data follows the same turn rule but allows
no probe. Write this reasoning into the report.

### ERROR and scoring

The referee records the index of the first impossible packet (`suspect_index`) and tells nobody.
Later packets are recorded but cannot become a second suspect.

| Event | Condition | Ruling | Points | Then |
| --- | --- | --- | --- | --- |
| ERROR by X | no suspect | `WRONG_ERROR` | X -1 | Turn unchanged; `error_barred = X` until X sends |
| ERROR by X | suspect is the peer's | `ERROR_CAUGHT` | X +1 | Cancel from the suspect |
| ERROR by X | suspect is X's, peer has replied | `ERROR_REPORTED` | X +1 | Cancel from the suspect |
| ERROR by X | the last packet in the history is X's own | not permitted | | |
| ERROR by X | X is `error_barred` | not permitted | | |
| Packet by X | suspect is X's, peer has replied | `ERROR_UNNOTICED` | both -1 | Cancel from the suspect, this packet included |
| Timeout of X | X is obliged | `TIMEOUT` | X -1 | Turn unchanged |

After a cancellation the history is cut before the suspect and the turn is the one that history
had. The suspect's sender may therefore send again. It is obliged too, except where it was the
blocked side in a window update turn: then the side that closed the window stays obliged, because
the blocked side may have no legal packet at all. `Ruling.cancelled` lists what was removed, for the screen and the graph.

While a missed impossible packet is pending and the peer has answered it, the turn is judged
without that packet and the later ones of its sender. Its wild `seq` or `length` would otherwise
make the sender look window blocked, and the peer would be asked to move twice.

The two refusals are checked first and depend only on what both players can see. A refusal that
depended on `suspect_index` would tell a player that their own packet was impossible, which the
assignment forbids. They also stop a side that closes the window with an impossible packet from
reporting itself before the peer could catch it.

### Ending

Either side may send `MatchEnded` at any time. It sets `is_over`; nothing is permitted afterwards.

### Done when

- Each row of the table has a test, with the sides swapped by parametrisation.
- Scenario 1 with the numbers of the slides (rwnd 50 after receiving 20 bytes) is a test.
- Applying the same event list twice gives equal states.
- ERROR on one's own last packet is refused whether or not that packet was impossible.
- A second ERROR after a wrong one is refused until a packet is sent.
- The zero window turn exception and its penalty are tested.

### Your report section

"rwnd = 0" and "Scoring" (how points are decided).

## Phases

| Id | Phase | State |
| --- | --- | --- |
| G1 | Turns, packets and the zero window exception | built |
| G2 | ERROR, scoring and cancellation | built |

## Open questions

Questions 3, 4, 7 and 8 of [the questions to the instructor](../INTEGRATION/QUESTIONS_TO_HOCA.md).
