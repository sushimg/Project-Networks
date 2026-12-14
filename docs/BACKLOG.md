# Backlog

Open work and defects, edited by hand. An unanswered question is not work; it stays in its design
topic.

- `ID`: `B-<n>`, taken from the "Next ID" line, which then goes up by one. Never reused.
- `Pri`: `P0` data lost or check broken, `P1` blocks other work, `P2` has a workaround, `P3`
  improvement.
- `State`: `open`, `blocked` (Done when names the blocker) or `decision` (waits on the owner).
- Finishing a row deletes it in the same commit; the changelog line cites the ID.

Next ID: B-20

| ID | Pri | State | Title | Done when |
| --- | --- | --- | --- | --- |
| B-12 | P2 | open | INTEGRATION: fill the member contributions, rehearse both demo parts and upload (phase I3) | the PDF and the zip are on Blackboard |
| B-13 | P1 | decision | INTEGRATION: ask the instructor the nine open questions | docs/design/INTEGRATION/QUESTIONS_TO_HOCA.md is empty and the topics hold the answers |
| B-14 | P1 | decision | PROTOCOL: accept a repeated zero window probe (question 9) | the verdict for both `seq` values is decided and tested |
| B-15 | P2 | open | SESSION: run a match on Linux and between two computers | both runs are done and what failed is fixed or has a row |
| B-16 | P2 | open | PLAYERS_AND_VIEWS: try the live window and typed moves at a real console | the window is checked on screen, also when closed mid match |
| B-17 | P3 | open | PLAYERS_AND_VIEWS: `MachinePlayer` creates its own detector, builder and trap setter | they are passed in as abstractions |
| B-18 | P3 | open | PLAYERS_AND_VIEWS: the views depend on the concrete `RecordFormatter` and `GraphRenderer` | they depend on abstractions |
| B-19 | P3 | open | SESSION: `Program.run` both composes and runs the program | composing and running are separate units |
