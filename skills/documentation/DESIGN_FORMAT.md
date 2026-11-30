# Design document format

Read from the `documentation` skill before writing or reshaping a document under `docs/design/`,
and before closing a work folder whose work made a decision.

A design document and a work folder record different things, and neither holds what the other
does. A reader opens a design document to learn what is being built and why. A reader opens a work
folder to learn what one piece of work did.

| | `docs/design/<TOPIC>/README.md` | `docs/agent/<YYYY_MM_DD>_<WORK_NAME>/` |
| --- | --- | --- |
| Answers | What are we building, and why this way? | What did this piece of work do and find? |
| Holds | The ruling, its reason, the structure, the phases, the open questions | Commit hashes, measurements, review findings, the working record |
| Never holds | A commit hash, a measurement log, a dated narrative of who built what | A decision that outlives the work |
| Kept | As long as the topic exists | Until closed, then deleted |

When a piece of work makes a decision, its closing commit writes that decision into the design
document and leaves the evidence in `REPORT.md`. The document links the work folder; it does not
copy it.

## The document

```
# <Title>

**Status:** <one of the four forms of AGENT_WORK.md>

## Problem
## Decision
## Design
## Phases
## Open questions
```

- Exactly these five `##` sections, in this order. A section with nothing to say says `None.`
- Headings below `##` are free. A `##` section of any other name is a finding: its content belongs
  under one of the five, or in a work folder.
- **Problem** is what is wrong or missing, as a reader who knows nothing of the project meets it.
- **Decision** is the ruling and the reason for it, in a few lines. The owner's words are written here.
- **Design** is the structure: interfaces, data, flows, the alternatives set aside and why.
- **Open questions** are what is undecided. An answered question moves into Decision or Design.

## The status line

One line, at most 160 characters. It says where the document stands, never how it got there. A
phase is named by its id in the table below, not described in the status.

## The phase table

`## Phases` holds one table with the columns `Id`, `Phase` and `State`.

| State | Meaning |
| --- | --- |
| `planned` | Not started |
| `building` | Work is under way |
| `built` | Merged and working as designed |
| `withdrawn` | Cancelled by the owner |

<!-- fact:begin phase-ships-topic -->
When every phase is `built` or `withdrawn`, the document's status becomes `Shipped`.
<!-- fact:end phase-ships-topic -->

## The topic and its metadata

The unit of design is the topic: a name that is a module (`AUDIO`, `ECS`) or a subject that spans
modules (`WEATHER`). A topic has one location, the folder `docs/design/<TOPIC>/`, whose `README.md` is
the design document. Nothing but `README.md` is directly in `docs/design/`.

Topics have two levels: the topic, and the pages and phases under it. A new idea about an
existing topic is a page and a phase in that topic, never a second topic. Clouds are a page of
`ATMOSPHERE`; a matter solver is a page of `MATTER`.

Under the status line, one field to a line, a design document carries:

| Field | Holds |
| --- | --- |
| `**About:**` | One sentence saying what the topic is, for the topic map |
| `**Modules:**` | Required: the paths of the modules the topic owns, separated by commas, or `none` |

**A module belongs to one topic.** A module path is named on the `**Modules:**` line of at most
one topic, and a path inside a module belongs to the topic that names the deepest module holding
it. A topic of no module, such as a release, writes `none` and
carries `**About:**` to say why.

Work refers to a topic through its phase ids; see `AGENT_WORK.md`.

## Size

A design document, the `README.md` of a topic folder, has at most 400 lines. Above that, the
detail that the Design section would hold moves into one page per phase in the same folder.
The pages carry no status and no fixed sections.
