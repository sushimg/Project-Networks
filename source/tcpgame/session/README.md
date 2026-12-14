# Session

**Describes:** `source/tcpgame/session`

This package runs one side of a match. One thread owns the state and reads one queue; the peer
link, the player and Ctrl+C only post to it.

## Entry points

| Name | Does |
| --- | --- |
| `ServerSession` | Orders events, keeps the response time, sends commits |
| `ClientSession` | Proposes events, applies commits, compares digests |
| `digest_state` | SHA-256 of a `MatchState` |

`run()` blocks until the match ends. A test calls `start()` and `process_pending()` instead and
moves a `ManualClock`.

## Dependencies

`tcpgame.protocol`, `tcpgame.game` and `tcpgame.ports`. It never imports `net`, `players`,
`console` or `timeline`.
