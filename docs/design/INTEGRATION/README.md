# Integration: review, demo and submission

**Status:** Open — I1 built; I2 and I3 left
**About:** Keeping the parts fitting, proving the six demo cases and preparing the submission.
**Modules:** tools, tests/support, source/tcpgame/ports
**Owner:** Mustafa Garip

## Problem

Four people build against interfaces. Someone must keep the interfaces honest, merge the work,
prove the demo cases end to end and submit one report and one zip file.

## Decision

The reviewer owns `main`, the interfaces, the layering table, the dependencies and the final
submission, and writes no part of another topic.

## Design

### Review of every pull request

1. `python -m tools check` is green in CI.
2. It stays inside the author's topic; an interface change is argued in the pull request.
3. SOLID is checked item by item, not as "quality".
4. Tests compare with expected values from the document or the design, not from the code.
5. The author can explain the code: the demo asks them to.

### End to end

One test per demo case of the project document, running two sessions over `MemoryPeerLink` with
scripted players, in both modes where the case applies.

### Submission

- `docs/guides/PROJECT_REPORT.md`, assembled from the sections named in each topic, plus member
  contributions taken from the commit history. Exported to PDF.
- Zip of the repository without `.venv`, `out`, `.git` and `docs/provided`, with the run instructions of
  `docs/getting_started/SETUP.md`.
- A rehearsal of both demo parts with the machine switches off.

### Order of merges

PROTOCOL and GAME_RULES do not depend on each other's code, nor do SESSION and
PLAYERS_AND_VIEWS: all four start at once against the test doubles in `tests/support/`. Two
things wait: the acceptance of V1 needs C1 and C2, and S3 composes the real classes, so it comes
after the others have merged their first working versions.

## Phases

| Id | Phase | State |
| --- | --- | --- |
| I1 | Repository, interfaces, tools and designs | built |
| I2 | End to end demo tests | planned |
| I3 | Report, packaging and rehearsal | planned |

## Open questions

Questions 1 and 2 of [the questions to the instructor](QUESTIONS_TO_HOCA.md).
