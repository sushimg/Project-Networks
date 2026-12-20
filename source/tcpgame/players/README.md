# Players

**Describes:** `source/tcpgame/players`

This package holds the machine that plays one side in auto mode. It keeps no game memory: it
derives its move from the public history with `ConnectionAnalyzer` and `PacketValidator`.

## Entry points

| Name | Does |
| --- | --- |
| `MachinePlayer` | A `Player`: declares ERROR, or builds a packet, or waits |
| `ErrorDetector` | Is there an impossible packet this side can score with? |
| `PacketSource` | The interface a machine takes its packets from; `None` means silence |
| `PacketBuilder` | A random possible packet, sometimes pretending a loss (15%) |
| `CappedPacketBuilder` | The demo machine: `min(longest, free window)` bytes, rwnd 100, silent at window 0 |
| `TrapSetter` | One field made impossible (15% of packets) |

`sets_traps=False` is `--no-traps`; a `PacketBuilder` made with `pretends=False` is `--no-pretend`;
`CappedPacketBuilder` is `--max-length N`. Together they are the demo setting.

## Dependencies

`tcpgame.protocol`, `tcpgame.game` and `tcpgame.ports`.
