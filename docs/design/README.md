# Design topics

| Topic | Covers |
| --- | --- |
| [PROTOCOL](PROTOCOL/README.md) | Which packets are possible; Go-Back-N and the window |
| [GAME_RULES](GAME_RULES/README.md) | Turns, ERROR, scoring, rwnd = 0 |
| [SESSION](SESSION/README.md) | Network, message format, ordering, timer, command line |
| [PLAYERS_AND_VIEWS](PLAYERS_AND_VIEWS/README.md) | Machine, console, timeline graph |
| [INTEGRATION](INTEGRATION/README.md) | Review, demo cases, submission (reviewer) |

## Taking a topic

1. Write your name on the `**Owner:**` line of an `unclaimed` topic. One topic per person.
2. Read the topic, then the interfaces it names.
3. Write your plan in `docs/agent/<YYYY_MM_DD>_<TOPIC>/PLAN.md`, with an `**Implements:**` line,
   and open a pull request with the name and the plan. Code follows once the reviewer accepts it.
