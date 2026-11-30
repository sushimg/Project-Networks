---
name: backlog
description: Use when asking what is left, what is next or what is open, when a defect, limitation or missing check turns up, when a piece of work is finished, when picking the next task, and before any commit, to read and write the repository's backlog, in a repository.
---

# Backlog

The backlog is the only list of remaining work and known issues. The repository's `AGENTS.md`
says where it is and how it is read and written: by commands or as a table. Follow that, never
the git log or memory. Where commands write it, no row is edited by hand and no file of it is read
for state, since it can be stale.

## The order of a session

1. **Start.** The owner's task first; with none, take the next entry by priority and age. With a
   task, check whether an entry covers it; the commit names it.
2. **Before changing a file**, read the open entries on it; they are yours to close.
3. **A defect turns up.** Add an entry when found: a known issue (a condition a reader meets,
   with its origin) or work (to build, fix or check). A change opens at most three on its own
   files; the rest is finished or kept in its work folder's entry. A decision entry is the
   owner's.
4. **Finish.** Close the entry in the same commit, with its changelog line. An entry on a changed
   file that stays open is named in the `Backlog:` line.
5. **Every commit** ends with `Backlog: <ID>` or `Backlog: none (<reason>)`.

With several agents, each reports "Backlog findings" and the one that dispatched them writes the
entries.

## Priority

When two fit, take the higher. The one home of the limits: late after the days given.

- `P0`: data lost, gate broken, release regressed, security fix after disclosure. 2 days.
- `P1`: a defect with no workaround, or other work waits on it. 14 days.
- `P2`: a defect with a workaround, or a missing check let one through. 90 days.
- `P3`: an improvement. 180 days, then reviewed.

## Excuses

Each excuse is followed by its answer.

- "I will note it in a commit message, a TODO or memory." Add an entry.
- "I will close it in a later commit." The same commit.
- "The rest of this change goes in new entries." Three at most; finish it.
- "I will pick the next task myself." With no owner task, take the next entry.
- "This commit is too small for an ID." `Backlog: none (<reason>)`.
