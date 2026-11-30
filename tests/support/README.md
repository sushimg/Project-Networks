# Test support

Test doubles for the interfaces, so each area is built before the others exist.

| File | Stands in for |
| --- | --- |
| `scripted_validator.py` | `PacketValidator` |
| `scripted_analyzer.py` | `ConnectionAnalyzer` |
| `memory_peer_link.py` | `PeerLink` |
| `scripted_player.py` | `Player` |
| `manual_clock.py` | `Clock` |
| `turn_taking_referee.py` | `Referee`: alternates turns, never scores |
| `lecture_example.py` | The ten-packet example of the project document, as data |
