# Console

**Describes:** `source/tcpgame/console`

This package is the text interface: it reads a human's moves and shows the match. It says why a
packet was impossible only after a ruling has cancelled it.

## Entry points

| Name | Does |
| --- | --- |
| `parse_line` | `seq ack rwnd length`, `error`, `history`, `help` or `quit` |
| `HumanPlayer` | A `Player` fed with typed lines |
| `LineReader` | The keyboard thread |
| `Screen` | A `MatchObserver` that writes each step, the turn and the score |
| `MatchLog` | A `MatchObserver` that writes the log file |
| `RecordFormatter` | The wording the screen and the log share |

## Dependencies

`tcpgame.protocol`, `tcpgame.game` and `tcpgame.ports`.
