# Design topics

| Topic | Owner | Covers |
| --- | --- | --- |
| [PROTOCOL](PROTOCOL/README.md) | Samed Can Canbeyli | Which packets are possible; Go-Back-N and the window |
| [GAME_RULES](GAME_RULES/README.md) | Boran Cem Göksu | Turns, ERROR, scoring, rwnd = 0 |
| [SESSION](SESSION/README.md) | Başar Metin | Network, message format, ordering, timer, command line |
| [PLAYERS_AND_VIEWS](PLAYERS_AND_VIEWS/README.md) | Murat Kayra Pamukçu | Machine, console, timeline graph |
| [INTEGRATION](INTEGRATION/README.md) | Mustafa Garip | Review, demo cases, submission (reviewer) |

## Taking a topic

1. Write your name on the `**Owner:**` line of an `unclaimed` topic. One topic per person.
2. Read the topic, then the interfaces it names.
3. Write one plan for the topic in `docs/agent/<YYYY_MM_DD>_<TOPIC>/PLAN.md`, opening like this:

   ```
   # Plan: PROTOCOL

   **Status:** Open — not started
   **Implements:** PROTOCOL#C1, PROTOCOL#C2
   ```

4. Open a pull request with your name and the plan, as in
   [Contributing](../CONTRIBUTING.md). Code follows once the reviewer accepts it.

## While you work

- The [backlog](../BACKLOG.md) has one row per phase. A commit names the row of the phase it
  advances; the plan commit advances none and says `Backlog: none (plan)`. This replaces the one row per work folder of `skills/documentation/AGENT_WORK.md`.
- Starting a phase sets its state to `building`; the pull request that completes it sets `built`,
  deletes its backlog row and adds the changelog line.
- With your last phase, move the plan's decisions into the topic and delete the plan folder.
