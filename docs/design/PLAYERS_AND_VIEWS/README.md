# Players and views: machine, console, timeline

**Status:** Shipped — 2026-12-14
**About:** The human and machine players, the text screen, the log and the packet flow graph.
**Modules:** source/tcpgame/players, source/tcpgame/console, source/tcpgame/timeline
**Owner:** Murat Kayra Pamukçu

## Problem

A person types packets or ERROR, a machine plays the other side in auto mode, and both screens and
a timeline graph show the match without revealing whether a packet is valid. Auto mode and the
graph are mandatory, and the slides give the graph 20 points.

## Decision

Both players implement `Player`, so the session cannot tell them apart. The machine holds no game
memory: it derives everything from the public history through `ConnectionAnalyzer` and
`PacketValidator`, with an injected `random.Random`. Views implement `MatchObserver` and learn
only what the referee announced. The graph uses Matplotlib, the one third-party package.

## Design

### Machine player

**Detecting.** Find the first entry of the history that has a violation against the entries before
it. If it is the peer's, declare ERROR. If it is the machine's own and the peer has replied since,
declare ERROR. This catches every impossible packet, as the demo requires.

**Building a packet** from `SendConstraints`: `seq = next_seq`; `ack` = the highest of
`ack_choices`; `rwnd` random between `low = max(min_rwnd(ack), 50)` and `max(low, 100)`;
`length` random from 1 to `min(max_length, 20)`.

**Demo setting** (`--max-length N`, needs `--no-pretend`): `CappedPacketBuilder` replaces the
random builder behind the `PacketSource` interface. `ack` is the highest of `ack_choices`, `rwnd`
stays 100 (never below `min_rwnd`), `length` is `min(N, max_length)`, and it returns nothing while
`is_blocked`. The instructor's machine of the demo works this way, so the same handout gives the
same answers every run.

**Pretending** (probability 0.15, off with `--no-pretend`): repeat the previous ack when there is
something newer to acknowledge.

**Traps** (probability 0.15, off with `--no-traps`): change exactly one field to a value the
constraints forbid, so the trap is certainly impossible.

When the machine is in `may_act` but not `obliged`, it only declares ERROR or stays silent.

### Console

- `HumanPlayer` accepts `seq ack rwnd length`, `error`, `history`, `help` or `quit`. A bad line
  is explained and asked again. `quit` works out of turn. `input()` cannot be cancelled, so one reader thread lives for the whole program and
  lines typed while no move is requested are discarded.
- The screen shows the last packets, the score, who must move and, after a ruling, what happened.
  It shows the time limit where it is known (see `SESSION`). It never shows validity earlier, not
  even for the player's own packet. Once a ruling has cancelled the impossible packet, it prints
  the rules that packet broke.
- A second observer writes `out/match-<side>.log` for the report.

### Timeline graph

Like the segment diagrams of the lecture: two vertical lines, time downwards, one slanted arrow
per event.

- Label: number, `seq`, `ack`, `rwnd`, `len`. ERROR and timeout have their own marks.
- Retransmissions and duplicate acks are highlighted.
- When a ruling cancels packets, their arrows turn dashed and grey, and the ruling and new score
  are written at that point.
- Saved as PNG after every record, on a thread of its own so drawing never delays the response
  timer. `--show-graph` opens a window that updates during the match.
- Long matches stay readable: the figure grows with the number of events. A saved picture holds
  the newest 300 rows and the window the newest 18; the title says how many are left out.

Separate the layout (records to a list of arrows and notes, tested without Matplotlib) from the
drawing.

### Done when

- With a fixed seed the machine's moves are reproducible.
- With both switches off every move passes the real validator over 1,000 turns, and every trap
  fails it. Both need `PROTOCOL` merged; until then test against `ScriptedAnalyzer`.
- The console parser has a table test of good and bad lines.
- The graph of `K_LECTURE_EXAMPLE` is readable and shows the retransmission.

### Your report section

"Auto Mode", and the graph and log of the "Sample Run": one game that covers all six graded
cases.

## Phases

| Id | Phase | State |
| --- | --- | --- |
| V1 | Machine player | built |
| V2 | Human player, screen and log | built |
| V3 | Timeline graph and live window | built |

## Open questions

None.
