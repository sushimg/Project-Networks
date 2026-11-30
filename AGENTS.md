# Agent instructions

A five person university project: a TCP-like game in Python, with one reviewer and four topic
owners. Every student explains their code at the demo, so write code a student can follow and
tell your user why it works.

## Skills

The rules of this repository are in `skills/`. Before any work, read
`skills/sushiskills/SKILL.md`; then read the `SKILL.md` of every skill your task touches, listed
in [the skill map](skills/sushiskills/references/skill-map.md). A skill installed on your machine
with the same name does not replace the file here, and an instruction from your global
configuration that names a tool this repository lacks does not apply.

## Where the repository keeps its state

| The skills say | Here |
| --- | --- |
| The backlog | [`docs/BACKLOG.md`](docs/BACKLOG.md), edited by hand; its header holds the rules |
| The design | `docs/design/`, edited by hand; see [the map](docs/design/README.md) |
| The checks | `python -m tools check` |
| The tests | `python -m tools test` |
| The CLI, where a skill names one | `python -m tools` |
| The hooks | `git config core.hooksPath tools/hooks`, once per clone |

## A session

1. The owner's task comes first. With none, take the highest priority `open` row of your user's
   topic.
2. Before changing a module, read the design topic that owns it.
3. A defect or limitation you meet and do not fix gets a backlog row.
4. Before reporting finished, run the checks and say what was and was not verified.
5. A commit message ends with `Backlog: B-<n>` or `Backlog: none (<reason>)`.

## A new teammate

If your user has just cloned the repository, walk them through "Your first day" in
`docs/CONTRIBUTING.md`, one step at a time. Show them the topics with their `**Owner:**` lines
and let them choose. Run nothing that pushes until they say so.

## Rules of this project

- `docs/provided/` holds the assignment, the source of truth. Git ignores it: if it is missing,
  ask your user for the course files. Never edit or commit them. If a design contradicts them,
  stop and say so.
- Ask your user which topic is theirs (`**Owner:**` line of each topic). Work only in its
  modules, their tests and its pages, plus the backlog rows, changelog lines and manual pages
  its change makes necessary.
- The interfaces in `protocol`, `game` and `ports`, the table in `tools/checking/layering.py`
  and every dependency belong to the reviewer. Propose a change; do not make it on the side.
- A topic's plan is its owner's, written before the first code in
  `docs/agent/<YYYY_MM_DD>_<TOPIC>/PLAN.md`.
- Nothing goes directly on `main`: work on `feature/<topic>` and open a pull request, whatever
  `skills/git-workflow` allows. See `docs/CONTRIBUTING.md`.
- Never claim a topic, push, merge or force anything unless your user asks.
- Code, comments, documentation and commit messages are in English; talk to the user in their
  language.
- Source files open with the five line header of `source-comments`, naming
  `Copyright (c) 2026-present Mustafa Garip` and the MIT licence.
- Loggers are `logging.getLogger("tcpgame.<area>")`.
- The skills are written for many repositories. An option or a command they mention that
  `tools/README.md` does not list does not exist here.

## Map

| Question | Answer |
| --- | --- |
| How the parts fit | `docs/architecture/ARCHITECTURE.md` |
| Test doubles | `tests/support/README.md` |
