# Net

**Describes:** `source/tcpgame/net`

This package carries `LinkMessage` values between the two programs over one TCP connection.

## Entry points

| Name | Does |
| --- | --- |
| `listen`, `accept_one`, `connect` | Open the connection |
| `MessageCodec` | One message as one line of JSON, format version 1 |
| `TcpPeerLink` | A `PeerLink` over a connected socket, with a reader thread |

The format is in the [SESSION design](../../../docs/design/SESSION/README.md). Every failure,
a bad line included, reaches the session as one `LinkClosed` with its reason.

## Dependencies

`tcpgame.protocol`, `tcpgame.game` and `tcpgame.ports`.
