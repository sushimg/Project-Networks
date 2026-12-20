# Changelog

## Unreleased

- 2026-12-20 — players: Added `--max-length N`, the demo machine with fixed answers; `MachinePlayer` takes its packet source as an argument (`capped_packet_builder.py`, `machine_player.py`, `program.py`).
- 2026-12-14 — docs: Added tutorials in English and Turkish, the course report and slide decks (`tutorial.md`, `docs/guides/`).
- 2026-12-14 — console: Fixed `history`, which listed cancelled packets until the next prompt (`human_player.py`).
- 2026-12-14 — net: Fixed a huge time limit from the peer or the command line (`message_codec.py`, `command_line.py`).
- 2026-12-14 — game: Fixed the turn after a missed impossible packet, which could charge the wrong side (`rules_referee.py`).
- 2026-12-14 — integration: Added a test for each demo case in each graded mode, closing B-11 (`tests/integration/`).
- 2026-12-14 — app: Added the `tcpgame serve` and `connect` commands, closing B-7 (`source/tcpgame/app/`).
- 2026-12-14 — timeline: Added the packet flow graph, saved as PNG and shown live, closing B-10 (`source/tcpgame/timeline/`).
- 2026-12-14 — console: Added the human player, the text screen and the match log, closing B-9 (`source/tcpgame/console/`).
- 2026-12-14 — players: Added the machine player with its two switches, closing B-8 (`source/tcpgame/players/`).
- 2026-12-14 — session: Added the server and client loops, response timer and state digest, closing B-6 (`source/tcpgame/session/`).
- 2026-12-14 — net: Added the JSON codec and TCP peer link, closing B-5 (`source/tcpgame/net/`).
- 2026-12-14 — ports: Added `Refusal` and `Settings` and gave `Proposal` an `after_index` (`link_message.py`).
- 2026-12-14 — protocol: Added Go-Back-N send constraints and the five validity rules, closing B-1 and B-2 (`source/tcpgame/protocol/`).
- 2026-12-14 — game: Fixed the turn after a cancellation, which could oblige a blocked side with no legal packet (`rules_referee.py`).
- 2026-12-05 — game: Implemented deterministic turns, scoring and cancellation (`RulesReferee`).
- 2026-11-30 — repo: Described the conda and virtual environment installs and what each file installs (`README.md`).
- 2026-11-30 — repo: Added a conda environment and a requirements file that install the development dependencies (`environment.yml`, `requirements.txt`, `README.md`).
- 2026-11-30 — repo: Updated the skills and tools from SushiSkills; the check now refuses a malformed changelog entry (`tools/check_repository.py`).
- 2026-11-30 — repo: Added the shared interfaces, test doubles, tools and design topics (`source/tcpgame/`, `tools/`, `docs/design/`).

