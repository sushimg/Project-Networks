# Architecture

**Describes:** `source/tcpgame/`, `tools/checking/layering.py`

## Areas

```
app                     composition root: the only place that names concrete classes
 |
session  net  console  players  timeline     adapters; none imports another
 |
ports                   PeerLink, Player, MatchObserver, Clock
 |
game                    events, state, Referee
 |
protocol                packets, history, ConnectionAnalyzer, PacketValidator
```

Dependencies point downwards only. `tools/checking/layering.py` holds the exact table and
`python -m tools check` enforces it. `protocol` and `game` are pure: no I/O, time or randomness.

## One event, end to end

```
client player -> client session -- Proposal --> server session
                                                  Referee.permits, Referee.apply
client session <-- Commit(index, event, digest) --
   Referee.apply, compare digest          both: MatchObserver.on_record -> screen, log, graph
```

The server sends `Settings` once, so the client knows the time limit, and answers a proposal it
will not apply with `Refusal`.

## Why this shape

| Need of the project | Answer |
| --- | --- |
| Both programs show the same score | One referee, one event order set by the server |
| Cancel from an impossible packet | Immutable state built from a history |
| Auto and two-player modes | Two implementations of `Player` |
| Four people working at once | Interfaces first, test doubles in `tests/support/` |
| Explain the code at the demo | One class per rule, no hidden state |
