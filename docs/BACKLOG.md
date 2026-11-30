# Backlog

Open work and defects, edited by hand. An unanswered question is not work; it stays in its design
topic.

- `ID`: `B-<n>`, taken from the "Next ID" line, which then goes up by one. Never reused.
- `Pri`: `P0` data lost or check broken, `P1` blocks other work, `P2` has a workaround, `P3`
  improvement.
- `State`: `open`, `blocked` (Done when names the blocker) or `decision` (waits on the owner).
- Finishing a row deletes it in the same commit; the changelog line cites the ID.

Next ID: B-14

| ID | Pri | State | Title | Done when |
| --- | --- | --- | --- | --- |
| B-1 | P1 | open | PROTOCOL: send constraints with Go-Back-N and window (phase P1) | the PROTOCOL constraint tests pass |
| B-2 | P1 | open | PROTOCOL: validity rules and validator (phase P2) | the lecture example has no violation and each rule has a boundary test |
| B-3 | P1 | open | GAME_RULES: turns and zero window exception (phase G1) | turn and timeout tests pass |
| B-4 | P1 | open | GAME_RULES: ERROR, scoring and cancellation (phase G2) | every row of the scoring table has a test |
| B-5 | P1 | open | SESSION: codec and TCP peer link (phase S1) | round trip and rejection tests pass |
| B-6 | P1 | open | SESSION: session loops, timer and digest (phase S2) | both loops pass over MemoryPeerLink |
| B-7 | P2 | open | SESSION: composition root and command line (phase S3) | two terminals play a match on localhost |
| B-8 | P1 | open | PLAYERS_AND_VIEWS: machine player (phase V1) | 1,000 switched-off turns are valid and every trap is not |
| B-9 | P1 | open | PLAYERS_AND_VIEWS: human player, screen and log (phase V2) | the parser table test passes and no validity is shown early |
| B-10 | P1 | open | PLAYERS_AND_VIEWS: timeline graph and live window (phase V3) | the lecture example graph shows the retransmission |
| B-11 | P2 | open | INTEGRATION: end to end demo case tests (phase I2) | six cases pass in their modes |
| B-12 | P2 | open | INTEGRATION: report, packaging and rehearsal (phase I3) | the PDF and the zip are uploaded |
| B-13 | P1 | decision | INTEGRATION: ask the instructor the eight open questions | docs/design/INTEGRATION/QUESTIONS_TO_HOCA.md is empty and the topics hold the answers |
