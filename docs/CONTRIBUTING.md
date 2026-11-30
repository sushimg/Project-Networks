# Contributing

1. Set up the repository ([Setup](getting_started/SETUP.md)).
2. Take a topic and send your plan ([Design topics](design/README.md)).
3. Work on `feature/<topic>`; commit under your own name, since the report lists who did what.
4. A change carries its tests, the pages it makes false and its changelog line. Delete the
   backlog row you finish, in the same commit.
5. `python -m tools check` passes.
6. Open a pull request. The reviewer merges.

A commit message ends with `Backlog: B-<n>` or `Backlog: none (<reason>)`.

An interface in `protocol`, `game` or `ports` is shared: change it only in its own pull request,
saying who is affected. Questions for the course assistant go through the reviewer.
