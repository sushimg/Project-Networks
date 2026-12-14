# Players

**Describes:** `source/tcpgame/players`

This package holds the machine that plays one side in auto mode. It keeps no game memory: it
derives its move from the public history with `ConnectionAnalyzer` and `PacketValidator`.

## Entry points

| Name | Does |
| --- | --- |
| `MachinePlayer` | A `Player`: declares ERROR, or builds a packet, or waits |
| `ErrorDetector` | Is there an impossible packet this side can score with? |
| `PacketBuilder` | A random possible packet, sometimes pretending a loss (15%) |
| `TrapSetter` | One field made impossible (15% of packets) |

`sets_traps=False` and `pretends=False` are `--no-traps` and `--no-pretend`, the demo setting.

## Dependencies

`tcpgame.protocol`, `tcpgame.game` and `tcpgame.ports`.
