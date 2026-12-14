# Project Networks: TCP Game

[![check](https://github.com/sushimg/Project-Networks/actions/workflows/check.yml/badge.svg)](https://github.com/sushimg/Project-Networks/actions/workflows/check.yml)
[![licence: MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)

A turn-based game over a simplified TCP-like protocol, built by five students as the term project
of a Computer Networks course.

## The game

Two programs, a server and a client, take turns sending packets of four values: `seq`, `ack`,
`rwnd` and `length`. Every packet must be possible in TCP, given the packets before it. A player
may send an impossible one as a trap; the other side scores by answering `ERROR`.

```mermaid
sequenceDiagram
    participant A as Client
    participant B as Server
    A->>B: seq=0 ack=0 rwnd=100 len=10
    B->>A: seq=0 ack=10 rwnd=100 len=20
    A->>B: seq=10 ack=20 rwnd=50 len=10
    Note over A,B: Impossible: A received 20 bytes, so its window cannot drop below 80
    B-->>A: ERROR
    Note over A,B: Server +1, the third packet is cancelled
    A->>B: seq=10 ack=20 rwnd=80 len=10
```

Lost data is resent with Go-Back-N after three duplicate acks; there is no retransmission timer.
A player plays another player or the machine, and the match is drawn as a packet timeline. The
full rules are in the course's assignment, which is not part of this repository.

## Play

After installing as below, in two terminals:

```
tcpgame serve                 # first
tcpgame connect               # second
```

Add `--player machine --no-traps --no-pretend` to one of them to play against the machine, and
`--show-graph` for the live timeline. The [tutorial](tutorial.md) ([Türkçe](egitici.md)) walks
through every demo case.

## Build

Needs Python 3.12 or newer. Every dependency version is pinned in `pyproject.toml` alone; the two
files below install from it and repeat no version.

| File | Installs |
| --- | --- |
| `requirements.txt` | The project in editable mode with its `dev` extra: pytest, pytest-timeout, ruff, mypy |
| `environment.yml` | A conda environment named `project-networks` with Python 3.12, then `requirements.txt` |

With conda:

```
conda env create -f environment.yml
conda activate project-networks
git config core.hooksPath tools/hooks   # once per clone
python -m tools check             # format, lint, types, tests, layering
```

After `pyproject.toml` changes, `conda env update -f environment.yml` brings the environment in
step.

With a virtual environment:

```
python -m venv .venv
.venv\Scripts\activate            # Windows
source .venv/bin/activate         # Linux, macOS
pip install -r requirements.txt
git config core.hooksPath tools/hooks   # once per clone
python -m tools check             # format, lint, types, tests, layering
```

The git hooks run the check, so commit inside the activated environment; outside it ruff, mypy and
pytest are missing and the commit is refused.

## Who owns what

Open work is in the [backlog](docs/BACKLOG.md).

| Topic | Owner | Covers | Demo cases |
| --- | --- | --- | --- |
| [PROTOCOL](docs/design/PROTOCOL/README.md) | Samed Can Canbeyli | Which packets are possible, Go-Back-N, the window | 1, 2, 3 |
| [GAME_RULES](docs/design/GAME_RULES/README.md) | Boran Cem Göksu | Turns, `ERROR`, scoring, `rwnd = 0` | 4, 5, 6 |
| [SESSION](docs/design/SESSION/README.md) | Başar Metin | Sockets, messages, ordering, timer, command line | all |
| [PLAYERS_AND_VIEWS](docs/design/PLAYERS_AND_VIEWS/README.md) | Murat Kayra Pamukçu | Machine player, console, timeline graph | auto mode, graph |
| [INTEGRATION](docs/design/INTEGRATION/README.md) | Mustafa Garip | Review, end to end tests, submission (reviewer) | all |


## How it fits together

```
app                                         composes everything
session  net  console  players  timeline    adapters, independent of each other
ports                                       PeerLink, Player, MatchObserver, Clock
game                                        events, state, Referee
protocol                                    packets, history, validity
```

Dependencies point downwards only, and the check command enforces it. The server orders the
events and both programs apply them to the same referee, so their scores match. Details are in
the [architecture](docs/architecture/ARCHITECTURE.md).

## Status

The game is playable in both modes and each demo case has an end to end test. Left before the
submission: the member contributions in the [report](docs/guides/PROJECT_REPORT.md), a rehearsal
and the upload.

## Documentation

Start at [docs/README.md](docs/README.md). Contributors read
[CONTRIBUTING](docs/CONTRIBUTING.md); coding agents read [AGENTS.md](AGENTS.md).

## Licence

MIT, see [LICENSE](LICENSE).

The working rules under `skills/` come from
[SushiSkills](https://github.com/SushiSystems/SushiSkills) by Mustafa Garip and Sushi Systems,
used under the [Apache License 2.0](skills/LICENSE). See [NOTICE.md](NOTICE.md) for what changed.
