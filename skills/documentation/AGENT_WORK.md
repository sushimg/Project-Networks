# Design documents and agent work

Read from the `documentation` skill before opening a design document or a work folder under
`docs/agent/`, or before closing a piece of work.

## One topic, one design document

- `docs/design/README.md` maps every topic to exactly one document. Before writing, look the
  topic up there. If a document exists, extend it; never open a second one on the same topic.
- A design document has the sections, the one-line status and the phase table of
  `DESIGN_FORMAT.md`. Its second line is its status, in one of four forms. Text may follow the date
  after a full stop.

  | Form | Meaning |
  | --- | --- |
  | `**Status:** Open — <where it stands>` | Intent with work left |
  | `**Status:** Shipped — <YYYY-MM-DD>` | Built as designed on that date |
  | `**Status:** Superseded — <YYYY-MM-DD> by <link>` | Replaced by another document |
  | `**Status:** Withdrawn — <YYYY-MM-DD>, <reason>` | Cancelled by the owner |

- A design document is the `README.md` of its topic folder. Above its maximum length (see "Size and
  one location" in `SKILL.md`) the detail moves into one page per phase beside it,
  and the topic map follows. The `README.md` carries the status; the pages carry none.
- The repository's backlog is the only list of open work and the only order. No TODO list, roadmap, journal, handover, milestone or priority file is
  under `docs/` outside `agent/` and `archive/`. Phases are in their design document, finished
  work in the changelog, a journal or a handover in the work folder that wrote it.

## Linking work to a design

A work folder that carries out a phase of a design says so under the status line of its first file,
one field to a line:

| Field | Holds |
| --- | --- |
| `**Implements:**` | `TOPIC#PHASE` items, separated by commas, naming phases in the topic's phase table |
| `**Designs:**` | Topics the work touches without carrying out one of their phases, separated by commas |

An audit or a tooling change that serves no design carries neither line. An item whose topic or
phase does not exist is a finding, so a renamed phase is found where the work cites it.

## Agent work lifecycle

1. **Open.** One folder: `docs/agent/<YYYY_MM_DD>_<WORK_NAME>/`. Before opening, check that no
   open folder already covers the work; if one does, continue it. The folder's first file
   (`SPEC.md`, else `PLAN.md`, else `REPORT.md`) carries a status line in the forms above.
   One backlog entry serves the folder and cites the folder's first file as its source. The jobs of a plan are rows of the plan and are no entries: every
   commit that carries one out names the folder's entry in its `Backlog:` line, and the entry
   closes with the folder.
2. **Work.** The folder holds at most `SPEC.md`, `PLAN.md` and `REPORT.md`. Each is rewritten
   in place as the work moves. A second review round replaces the first `REPORT.md`; it is not
   a new file. Whoever does the work records each step in the folder right after finishing
   it, naming the    commit, and does not ask first or wait for the end.
3. **Close.** Whoever closes the work, in one commit: writes the changelog line, dates the work
   folder's status and the design status, writes the decisions the work made into its design
   document, closes and adds the backlog entries, updates the module
   READMEs and manual pages the work made false.
4. **Delete.** A closed work folder, and a design document that is `Superseded` or `Withdrawn`, is
   deleted: the version history keeps it, and the decisions it made are already in the topic. The
   age is computed from the date in the status line, never from a commit date, which a pass over
   many files would change. It is deleted once closed for longer than the repository's grace period, or at close
   where it sets none. A `Shipped` design document stays as the record of its decisions and their
   reasons; what the code now is belongs on the module page.

## Who writes where

An agent whose change makes a page it may not write false reports the page and the exact
lines. The one that dispatched it corrects them in the commit that closes that piece of work. A
report of a false page does not correct it.
