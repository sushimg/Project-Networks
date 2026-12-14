# Changelog

## Unreleased

- 2026-12-14 — protocol: Added Go-Back-N send constraints and the five validity rules, closing B-1 and B-2 (`source/tcpgame/protocol/`).
- 2026-12-14 — game: Fixed the turn after a cancellation, which could oblige a blocked side with no legal packet (`rules_referee.py`).
- 2026-12-05 — game: Implemented deterministic turns, scoring and cancellation (`RulesReferee`).
- 2026-11-30 — repo: Described the conda and virtual environment installs and what each file installs (`README.md`).
- 2026-11-30 — repo: Added a conda environment and a requirements file that install the development dependencies (`environment.yml`, `requirements.txt`, `README.md`).
- 2026-11-30 — repo: Updated the skills and tools from SushiSkills; the check now refuses a malformed changelog entry (`tools/check_repository.py`).
- 2026-11-30 — repo: Added the shared interfaces, test doubles, tools and design topics (`source/tcpgame/`, `tools/`, `docs/design/`).

