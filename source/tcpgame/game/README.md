# Game rules

**Describes:** `source/tcpgame/game`

This package owns match events, state, scores and the referee contract. `RulesReferee` applies
events to immutable state and returns any rulings.

## Entry points

`Referee` defines `initial_state`, `permits` and `apply`. `RulesReferee` implements that contract.
Its constructor takes a `PacketValidator` and a `ConnectionAnalyzer`.

## Dependencies

The game package depends on packet and connection contracts from `tcpgame.protocol`. It does not
use clocks, sockets or console input. A session supplies timeout events.
