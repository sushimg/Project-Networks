# Protocol

**Describes:** `source/tcpgame/protocol`

This package owns packets, the connection history and the question "is this packet possible in
TCP?". Everything is derived from the history; nothing is stored beside it, so cancelling packets
is just using a shorter history.

## Entry points

| Name | Answers |
| --- | --- |
| `HistoryConnectionAnalyzer.constraints(history, sender)` | What may `sender` send now? |
| `RuleBasedValidator.violations(history, candidate)` | Which rules does this packet break? |

`K_VALIDITY_RULES` holds one object per rule (`LEN-1`, `LEN-2`, `SEQ-1`, `ACK-1`, `WND-1`).

## Dependencies

None outside the standard library. The package does no I/O and uses no clock or randomness.
