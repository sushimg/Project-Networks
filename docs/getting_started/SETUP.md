# Setup

**Describes:** `pyproject.toml`, `tools/__main__.py`

Needs Python 3.12 or newer and git. Copy the two course files into `docs/provided/`, which git
ignores: `Project Document - TCP Game (revised).docx` and `Term Project - TCP Game.pptx`.

Windows:

```
python -m venv .venv
.venv\Scripts\activate
```

Linux, macOS:

```
python3 -m venv .venv
source .venv/bin/activate
```

Then, on both:

```
pip install -e ".[dev]"
git config core.hooksPath tools/hooks
python -m tools check
```

`OK` on the last line means the environment is ready.

**Keep the environment active when you commit.** The hook runs the `python` it finds; without
`.venv` the commit fails with `No module named ruff`.

| To | Run |
| --- | --- |
| Run all tests | `python -m tools test` |
| Run one test | `python -m pytest tests/<area>/test_<name>.py` |
| Fix formatting | `python -m ruff format source tests` |

Every test is marked `small`, `medium` or `large`; it fails after 1, 10 or 120 seconds
(`tests/conftest.py`).

## Run the game

Without the development tools, `pip install -e .` is enough. Then, in two terminals:

```
tcpgame serve
tcpgame connect
```

The [tutorial](../../tutorial.md) lists every switch and walks through the demo cases.
