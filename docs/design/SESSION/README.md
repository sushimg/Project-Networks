# Session and network: two programs, one history

**Status:** Shipped — 2026-12-14
**About:** The TCP connection, the message format, the event order, the timer and the command line.
**Modules:** source/tcpgame/session, source/tcpgame/net, source/tcpgame/app
**Owner:** Başar Metin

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

One thread owns the state and reads one `queue.Queue`. The peer link and the player post to it.
There is no timer thread: the server waits with `queue.get(timeout=deadline - clock.now())` and
commits a timeout when the deadline has passed. Keep "handle one item" and "expire if due" as
separate methods, so a `small` test drives the loop with `ManualClock` and no thread.

- **Server:** on its player's event or a client `Proposal`, ask `Referee.permits`; if true, apply,
  send `Commit(index, event, digest)`, notify observers. At the start it sends `Settings`, so the
  client can show the time limit.
- **Client:** its player's event is checked with `permits` and sent as a `Proposal`. State changes
  only on `Commit`. A digest that differs ends the match with an error naming the index.
- At the start and after each commit: withdraw the player, then request a move if this side is in
  `may_act`. Each request has a ticket, and an answer to an older ticket is ignored.
- **Refused events** are reported with a reason. One from the program's own player is asked for
  again at once, or the match would stall. The server answers a refused `Proposal` with `Refusal`,
  which is how a program fault or a race is "handled gracefully" (FAQ Q4 of the assignment).
- **Stale proposals:** a `Proposal` carries `after_index`, the number of commits its sender had
  seen. If the history changed after that, the server refuses it, so no packet is ever judged
  against packets its sender had not seen. A timeout or a wrong ERROR changes no history and
  makes nothing stale.
- The server rejects a proposal whose side is not the client, and any proposed timeout.
- **Protocol misuse** ends the match with one error line: a `Commit` received by the server, a
  `Proposal` received by the client, a gap in the index, a commit the client's referee refuses,
  an `after_index` from the future.
- **End:** each loop has `run()`, which returns when a commit sets `is_over` or the link closes.
  A `LinkClosed` after `is_over` is normal; before it, the program prints the reason.
- **Link errors:** a bad line, a socket error, end of stream or a failed `send` reach the loop as
  `LinkClosed(reason)`; nothing is raised across threads. Closing the link yourself delivers none.

`index` counts committed events from 1. `MatchRecord.at_seconds` is measured from the start of
`run()` on that program's own clock.

### Timer

Default 60 s, set with `--time-limit` on the server. It starts with the first committed packet and
restarts on every later commit except a wrong ERROR, which must not buy time. It counts for
`obliged`. Use the `Clock` port: the real clock reads `time.monotonic` and lives in `app`.

### Message format

UTF-8, one JSON object per line, at most 64 KiB including the newline.

```json
{"format_version": 1, "type": "settings", "time_limit_seconds": 60}
{"format_version": 1, "type": "proposal", "after_index": 0,
 "event": {"type": "packet", "side": "client",
           "packet": {"seq": 0, "ack": 0, "rwnd": 100, "length": 10}}}
{"format_version": 1, "type": "commit", "index": 1, "digest": "<sha256 hex>",
 "event": {"type": "packet", "side": "client",
           "packet": {"seq": 0, "ack": 0, "rwnd": 100, "length": 10}}}
{"format_version": 1, "type": "commit", "index": 2, "digest": "<sha256 hex>",
 "event": {"type": "error", "side": "server"}}
{"format_version": 1, "type": "refusal", "after_index": 1, "reason": "it is not your turn"}
```

Event types are `packet`, `error`, `timeout` and `end`; all carry `type` and `side`, and only
`packet` also carries `packet`. `side` is `client` or `server`. The four packet values are JSON
integers from -2^32 to 2^32 (`K_FIELD_LIMIT`), negative ones included, since impossible packets
must travel; a boolean is not an integer. A missing or unknown field, a longer line or anything
but UTF-8 JSON raises `TcpGameError`, and the link reports it as `LinkClosed`.

The digest is SHA-256 over the UTF-8 JSON of `MatchState` with every field, written with
`sort_keys=True` and `separators=(",", ":")`. Enum members are written by value and `may_act` as a
list sorted by that value: a `frozenset` has no stable order between two processes.

### What you implement

- `net`: a `PeerLink` over `socket`, with a reader thread; encoding in its own class.
- `session`: the server loop and the client loop as two classes with one shape.
- `app`: the composition root and the command line, the only place that names concrete classes.

```
tcpgame serve   --port 5000 --player human|machine --time-limit 60
tcpgame connect --host 127.0.0.1 --port 5000 --player human|machine --wait 10
common:         --host --no-traps --no-pretend --max-length N --seed N --graph PATH --log PATH --show-graph --verbose
```

Defaults: host `127.0.0.1`, port 5000, `--player human`, 60 s, a random seed, graph
`out/game-<side>.png` and log `out/match-<side>.log`; the side is in the name so that two programs
in one folder never write the same file. `--wait` is how long `connect` keeps trying, so the two
may be started in either order. `serve --port 0` picks a free port and prints it.

With `--show-graph` the session runs on a second thread and the window on the main one. The first
Ctrl+C ends the match for both programs; a second stops at once.

Two-player mode is both programs with `--player human`; auto mode gives one of them `machine`.
The two machine switches and `--max-length` apply to the machine player; `--max-length` needs
`--no-pretend`, and the parser refuses it otherwise.

### Done when

- Server and client loops are tested together over `MemoryPeerLink` with `ScriptedPlayer` and
  `TurnTakingReferee`.
- The codec round-trips every message and rejects a bad version, a missing field and a long line.
- One `medium` test plays the lecture example over a localhost socket.
- A player disconnecting ends the other program with a one line message.
- Two terminals play a match on localhost (S3).
- The digest test builds a state with both sides in `may_act`.

The shared doubles never return a ruling, submit late or record. Write those you need in
`tests/session/`.

### Your report section

"Introduction & Architecture", "Message Format", and how the two sides are kept in agreement.

## Phases

| Id | Phase | State |
| --- | --- | --- |
| S1 | Codec and TCP peer link | built |
| S2 | Session loops, timer and digest | built |
| S3 | Composition root and command line | built |

## Open questions

None.
