# Session and network: two programs, one history

**Status:** Open — contracts built, area not started
**About:** The TCP connection, the message format, the event order, the timer and the command line.
**Modules:** source/tcpgame/session, source/tcpgame/net, source/tcpgame/app
**Owner:** unclaimed

## Problem

Two programs must apply the same events in the same order and show the same score, while two
players type, a peer sends and a timer runs at the same time.

## Decision

The server is the only sequencer. Both programs run the same referee, but only the server decides
the order: the client proposes, the server commits. Scores agree because the inputs are the same,
and a state digest on every commit proves it. Only the server creates `ResponseTimedOut`, so two
clocks never disagree. The socket is plain TCP with newline-delimited JSON, chosen because it can
be read in a capture and in the report.

## Design

### Session loop

One thread owns the state and reads one `queue.Queue`. The peer link, the player and the timer
only post to it.

- **Server:** on its player's event or a client `Proposal`, ask `Referee.permits`; if true, apply,
  send `Commit(index, event, digest)`, notify observers. A refused event is dropped.
- **Client:** its player's event is checked with `permits` and sent as a `Proposal`. State changes
  only on `Commit`. A digest that differs ends the match with an error naming the index.
- After each commit: withdraw the player, then request a move if this side is in `may_act`.
- The server rejects a proposal whose side is not the client, and any proposed timeout.

### Timer

Default 60 s, set with `--time-limit` on the server. It starts after the first commit and restarts
on every commit except a wrong ERROR, which must not buy time. It counts for `obliged`. Use the
`Clock` port; tests use `ManualClock`.

### Message format

UTF-8, one JSON object per line, at most 64 KiB.

```json
{"format_version": 1, "type": "proposal",
 "event": {"type": "packet", "side": "client",
           "packet": {"seq": 0, "ack": 0, "rwnd": 100, "length": 10}}}
{"format_version": 1, "type": "commit", "index": 1, "digest": "<sha256 hex>",
 "event": {"type": "error", "side": "server"}}
```

Event types: `packet`, `error`, `timeout`, `end`. Every field is validated on read; a bad line
raises `TcpGameError`. The digest is SHA-256 of a canonical JSON form (sorted keys) of
`MatchState`.

### What you implement

- `net`: a `PeerLink` over `socket`, with a reader thread; encoding in its own class.
- `session`: the server loop and the client loop as two classes with one shape.
- `app`: the composition root and the command line, the only place that names concrete classes.

```
tcpgame serve   --port 5000 --player human|machine --time-limit 60
tcpgame connect --host 127.0.0.1 --port 5000 --player human|machine
common:         --no-traps --no-pretend --seed N --graph out/game.png --show-graph
```

Two-player mode is both programs with `--player human`; auto mode gives one of them `machine`.
The two machine switches apply to the machine player.

### Done when

- Server and client loops are tested together over `MemoryPeerLink` with `ScriptedPlayer`.
- The codec round-trips every message and rejects a bad version, a missing field and a long line.
- One `medium` test plays the lecture example over a localhost socket.
- A player disconnecting ends the other program with a one line message.

### Your report section

"Introduction & Architecture", "Message Format", and how the two sides are kept in agreement.

## Phases

| Id | Phase | State |
| --- | --- | --- |
| S1 | Codec and TCP peer link | planned |
| S2 | Session loops, timer and digest | planned |
| S3 | Composition root and command line | planned |

## Open questions

- `--show-graph` needs the graph window on the main thread. Agree with the PLAYERS_AND_VIEWS owner
  on how `app` runs the session beside it.
