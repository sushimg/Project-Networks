# Keeping the manual true: detail

Read this when a documentation check reports a finding you do not understand, when a page passes
its maximum length, when writing a source example, a `Describes:` line or a fact marker, or when
about to leave a page unchanged after a change to what it describes.

## What the manual is

The manual is the root `README.md`, every document under `docs/` outside `agent/`, `archive/`
and the changelog, and every `.md` page under the source folders: each `README.md`, and each page
named after the file it describes (`test_tensor.md` beside `test_tensor.cpp`), which its folder's
README links.

## Names and examples

Every name and path a page writes in code exists in the source, and every example comes from a
file. A sentence that describes behaviour the code does not have is found only by a reader. A
design document states intent, so its names are not looked up.

## Edit by replacing the text

A page does not say `previously`, `no longer`, `used to`, `was renamed`, `formerly`, `as of v`,
`new in v`, `up to v` or `deprecated since`. What changed is in the changelog; a defect that still
affects a reader is a known issue in the backlog.

## Above the maximum length

| Page | Above its maximum |
| --- | --- |
| Root `README.md` | Move the detail into the manual and link it |
| Manual page | Split by subject into pages the index links |
| Module README | Move each part to the README of the folder it describes, or to a page beside the file it describes |
| Design document | Pages beside its `README.md`, one per phase |

## Duplicated passages, examples, dashes

- A repeated paragraph of 300 characters or more is the one that must become a sentence and a
  link.
- A source example in a manual page is taken from a file the build compiles, and a line within
  three lines after it cites that file: ``Source: `applications/examples/quickstart.cpp` ``.
  Every line of the example is a line of that file; `// ...` marks an omission.
- An example no file can back carries `Source: not compiled`. Reduce their number.
- No em dash in the prose of a page; `humanizer` gives the repair. The changelog entry and the
  design status line keep theirs.

## Pages follow what they describe

- A path in a `Describes:` line is a file or a folder, and a folder covers everything below it.
- A README also describes the entries of its own folder. A commit that adds an entry to that
  folder, or removes one whole, needs the README in the same commit. Editing a file inside an entry
  does not.
- `Docs: none (<reason>)` waives every page of the commit. A reason of no words is a refusal.
- `docs/agent/`, `docs/design/` and the backlog are not followed; they have their own rules or
  end with the work.

## Facts with one location

- An id is lower-case words joined by `-`, and unique in the repository. The id identifies the
  fact; a line number or a heading does not.
- A quote holds its fact's text exactly; one that differs by a character is a finding.
- A paraphrase's `<!-- follows: ID -->` line is indented when it is in a list item.

## Excuses

- "I will write a quick note in a new file so the next agent sees it." → the work folder.
- "This review deserves its own file." → replace `REPORT.md`.
- "I will read the backlog or the design map to see what is left or designed." → read them as `backlog` and `design` say.
- "I will update the changelog at the end of the week." → it is part of the commit.
- "`docs/` is outside my write list, so I reported it." → `AGENT_WORK.md`, on a reported page.
- "The manual is a later stage of the plan." → the page is part of the change that made it false.
- "The module README is updated, that is enough." → `git grep` the name over `README.md` and
  `docs/`; every hit belongs to this change.
- "I will add a note that this changed." → replace the text; the changelog holds the change.
- "I will keep the old paragraph in case." → delete it; git keeps it.
- "The page is long because the subject is large." → a subject that large is more than one page.
- "I will copy the sentence into the other page." → give it a location and quote it, or link it.
- "The page still reads true, so I leave it." → add `Docs: <page> unchanged (<reason>)`; the
  reason is the proof.

## Detail beyond the skill page

- Documentation is split by what it records, and each kind has one location: a fact written in
  two places can come to say two different things.
- Placement, item 5: the version history keeps a page about finished work, so the page is deleted.
- Which format to read: opening or extending a design document, or opening or closing a work
  folder under `docs/agent/`, is `AGENT_WORK.md`; writing or reshaping a design document
  (sections, status line, phase table) is `DESIGN_FORMAT.md`; a changelog entry or moving a release
  section is `CHANGELOG_FORMAT.md`; a backlog entry is the `backlog` skill. What is left or next, what a module is meant to be or who owns it, a
  defect found, work finished, a decision made: the `backlog` and `design` skills.
- Architecture and guide pages are never a stage at the end of a plan.
- A page is written for a reader who knows nothing of the project: what the thing is, how to use
  it, then the detail.
- A fact gets a location and an id when two pages must say the same thing.
