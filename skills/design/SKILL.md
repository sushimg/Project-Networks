---
name: design
description: Use when asking what a module is meant to be, who owns a module or what a phase of a design says, before changing a module, when a decision is made, when a design topic is opened or extended, or when a phase starts or finishes, to read and write the repository's design topics, in a repository.
---

# Design

A design topic holds the intent of one subject. The repository's `AGENTS.md` says how topics are
read and written: by commands or by hand. Follow that; where commands write them, never the
topic map or the git log, which can be stale. Format: `DESIGN_FORMAT.md` and
`AGENT_WORK.md` of `documentation`.

## The order of work

1. **Before changing a module,** read the topic that owns its path; the change keeps its intent.
2. **A decision is made** while working: write it into that topic's Decision or Design section
   in the same commit as the work.
3. **A new subject** is a new topic only when no topic owns its modules. A new idea about an
   existing topic is a page and a phase of it, never a second topic.
4. **A phase moves** in the phase table. The topic ships when its last phase is built or
   withdrawn.
   <!-- follows: phase-ships-topic -->
5. **Work that carries out a phase** says so in its work folder's `Implements` line.
6. **The status line** states the document's current state and never its history.

## Excuses

- "This topic is slightly different, so it gets its own document." Extend the topic that owns the module.
- "I will change the phase table to match what I built." A phase moves when its work does.
- "The decision is in the commit message." In the topic, in the same commit.
