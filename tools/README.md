# tools

These commands use the standard library only; the project itself needs Python 3.12 or newer. Run from the repository root.

| Command | Does |
| --- | --- |
| `python -m tools check` | Backlog table, skill front matter, links, then every step of `steps.toml` |
| `python -m tools test` | The steps marked `test = true` |
| `git config core.hooksPath tools/hooks` | Installs the hooks, once per clone |

`steps.toml` and this file belong to this repository. A step is `name`, `command`, `requires`
(a path whose absence skips it) and optionally `test = true`. The other files come from
SushiSkills; `init_manifest.json` records them, and they are updated from there, not edited here.

## This repository's own checkers

| File | Checks |
| --- | --- |
| `checking/layering.py` | Each area imports only what its table allows |
| `checking/headers.py` | Licence header, module docstring, no comment markers |
