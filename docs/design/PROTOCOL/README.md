# Protocol: what a packet may contain

**Status:** Shipped — 2026-12-14
**About:** The TCP-like rules: which values a side may send next, and why a packet is impossible.
**Modules:** source/tcpgame/protocol
**Owner:** Samed Can Canbeyli

## Problem

Both programs must know, for every packet, whether it is possible in TCP given the packets before
it. The machine player also needs the opposite question: what may it send now? Demo cases 1, 2 and
3 test this part directly, and cases 4 to 6 depend on it.

## Decision

All state is derived from the history of `Transmission` values; nothing is stored beside it. A
rollback is then only a shorter history. One analyzer computes `SendConstraints` once, and the
validator judges a packet against those constraints, so the two cannot disagree.

Each validity rule is its own class behind one interface, held in one tuple. A new rule is a new
class and one new entry.

## Design

### Interfaces you implement

| Interface | Used by | Contract |
| --- | --- | --- |
| `ConnectionAnalyzer` | game, players | `constraints(history, sender) -> SendConstraints` |
| `PacketValidator` | game, players | `violations(history, candidate) -> tuple[Violation, ...]` |

Both are pure: same input, same output, no state, no I/O, no randomness.

### Deriving the constraints for side S, with peer R

Initial values on both sides: seq 0, ack 0, rwnd 100.

**`ack_choices`.** Start from the ack of S's last packet (0 if none). Walk R's packets sent since
then, in order. From any value `v` already reachable, a packet with `seq <= v < seq + length`
makes `seq + length` reachable too. The result is every reachable value in ascending order, so
the first one is S's previous ack: S may always repeat its
old ack (it pretends a loss), and may advance only over in-order data (Go-Back-N discards the
rest).

**`last_rwnd` and `min_rwnd(ack)`.** The window may close only by the bytes the packet newly
acknowledges: `max(0, last_rwnd - (ack - previous ack))`. Data that Go-Back-N discarded, or that
S pretends it lost, never filled the buffer, so it justifies no shrink. The minimum depends on
the ack the packet carries, which is why it is a method. Any larger value is legal.

**`next_seq`.** Replay the whole history, keeping `snd_next`, `snd_max` (highest byte sent plus
one), the last ack seen from R and how often in a row it was seen.

- A packet of S sets `snd_next = seq + length` and raises `snd_max`.
- A packet of R with a new ack value resets the count to 1; the same value adds 1.
- A packet of R with `ack > snd_next` sets `snd_next = ack`.
- A repeat adds to the count only while `ack < snd_max`: an ack repeated with nothing in flight is
  a window update, not a duplicate. Without this, the count could pass 4 while there was nothing
  to resend and retransmission would never start.
- When the count reaches 4 (three duplicates), set `snd_next = ack` and reset the count to 1.
  Another three duplicates trigger again, so a lost retransmission cannot stall the connection;
  there is no timeout to do it.

So S has exactly one legal `seq` at any moment: retransmission starts neither earlier nor later
than the third duplicate. After going back, S resends in order from there; segment lengths may
differ from the first transmission, as TCP allows.

**`max_length` and `is_blocked`.** `usable = max(0, R's last ack + R's last rwnd - next_seq)`.
`is_blocked` is `usable == 0`. `max_length` is `usable` when positive; otherwise 1 when R
advertises rwnd 0 (zero window probe) or when R is blocked too (so the two sides cannot deadlock);
otherwise 0.

### Validity rules

| Id | Impossible when | TCP reason |
| --- | --- | --- |
| `LEN-1` | `length < 1` | Fixed by the game |
| `LEN-2` | `length > max_length` | A sender never exceeds the advertised window |
| `SEQ-1` | `seq != next_seq` | Bytes are numbered continuously; going back needs three duplicates |
| `ACK-1` | `ack` not in `ack_choices` | Acks are cumulative, never decrease, never cover unseen data |
| `WND-1` | `rwnd < min_rwnd(ack)` | The window closes only as data fills the buffer |

`violations` returns every broken rule, not the first one: the report and the logs show all.

### Shape

One class per rule behind `ValidityRule.check(packet, constraints) -> Violation | None`, listed
in `K_VALIDITY_RULES`; `HistoryConnectionAnalyzer`; and `RuleBasedValidator`, which takes the
analyzer and the rules through its constructor. The package
[README](../../../source/tcpgame/protocol/README.md) names the entry points.

### Done when

- `K_LECTURE_EXAMPLE` (`tests/support/lecture_example.py`) validates with no violation, packet by
  packet.
- Each rule has a test with a packet just inside and just outside its limit.
- After two unread 20 byte packets, an ack of 0 with a window below the last one is impossible.
- Tests cover: retransmission attempted after two duplicates (impossible), new data after the
  third (impossible), resending packets 5 and 7 after packet 10, a second go-back after three
  further duplicates, a zero window probe, the two-sides-blocked case.

### Your report section

"Validity Rules": the table above in your words, with one worked example per rule.

## Phases

| Id | Phase | State |
| --- | --- | --- |
| C1 | Send constraints, including Go-Back-N and the window | built |
| C2 | Validity rules and the validator | built |

## Open questions

Questions 5, 6 and 9 of [the questions to the instructor](../INTEGRATION/QUESTIONS_TO_HOCA.md).
