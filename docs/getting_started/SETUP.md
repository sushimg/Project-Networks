# Setup

**Describes:** `pyproject.toml`, `tools/__main__.py`

Needs Python 3.12 or newer and git. Copy the two course files (the project document and the
slides) into `docs/provided/`; git ignores that folder.

```
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Linux, macOS
pip install -e ".[dev]"
git config core.hooksPath tools/hooks   # once per clone
python -m tools check
```

`OK` on the last line means the environment is ready.

Running the game is added here with the command line (`SESSION`, phase S3).
