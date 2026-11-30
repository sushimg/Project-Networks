# The documentation tree

Read this when creating a repository's initial `docs/` layout, adding a folder or file under `docs/`, or when a check reports an entry, a name or a missing file.

```
docs/
    README.md                     manual index; links to every document outside agent/ and archive/
    CONTRIBUTING.md               what must be documented, how a change is merged
    DOCUMENTATION_STYLE_GUIDE.md
    getting_started/  architecture/  guides/
    reference/
        CHANGELOG.md  GLOSSARY.md
    BACKLOG.md or backlog/        remaining work and known issues, in the form the repository uses
    design/
        README.md                 topic -> design document map
        <TOPIC>/README.md         current intent of one topic, with a status line; pages beside it
    agent/
        <YYYY_MM_DD>_<WORK_NAME>/ one folder per piece of agent work
            SPEC.md  PLAN.md  REPORT.md
    archive/                      no longer edited, only in a repository that has not retired it
<module>/README.md                the module's own facts, beside the code
<folder>/<file>.md                one file's facts, beside it, when its README would exceed its maximum length
```

No other folder under `docs/`. No other file names inside a work folder.

Required in every repository: `README.md`, `CONTRIBUTING.md`, `DOCUMENTATION_STYLE_GUIDE.md`,
the two files under `reference/`, `design/README.md` and the backlog. The other folders appear when they have
content.

## Names

- Files: `UPPER_SNAKE_CASE.md`. Work folders: `YYYY_MM_DD_UPPER_SNAKE_CASE`.
- Every link and cited path resolves. Example paths are in code spans, never live links.
