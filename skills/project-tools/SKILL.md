---
name: project-tools
description: Use when adding a repository's tools/ folder, writing or changing a checker, running a manual audit of comments, layering, documentation layout or changelog, or before reporting work as finished, in a repository.
---

# Project Tools

**Describes:** the check command of a repository and its `tools/`

A repository has one check command, named in its `AGENTS.md`. It reads and never builds or
rewrites the tree it checks, and prints only failures. A repository adds checkers; it never drops
one to make a change pass.

- A checker prints `path:line: rule_name: message` and exits 1 on a finding.
- One `rule_<what>` function and one table row per rule; settings only as named constants or in
  one settings file; no side effects. A checker never reads a git-ignored file.
- A checker has tests. Python checkers use the standard library only.
- Shared checkers that come from a package are changed there; none is copied into `tools/`.
- Install the git hooks once per clone. A hook is never skipped.
- A list of known findings only shrinks, and each of its lines names an open backlog entry. A
  failing test is never listed.
- Run the check command before reporting finished and before every commit. A claim that it passed
  carries the command and its pasted output.
- A check no tool does is a review item, and the report says it was not machine checked.
- Dropping a backlog entry whose work is not done, and a design document's new status, are the
  owner's decisions.
