# Contributing

## Your first day

You need write access to the GitHub repository (ask the reviewer, Mustafa Garip) and the two
course files.

1. Follow [Setup](getting_started/SETUP.md) until `python -m tools check` prints `OK`.
2. Read [Design topics](design/README.md) and find the one with your name on its `**Owner:**`
   line.
3. `git switch -c feature/<topic>`, for example `feature/session`.
4. If the topic is `unclaimed`, write your name on its `**Owner:**` line.
5. Write the plan. For each phase it lists the files to add, the tests in the order you write
   them, and what you are unsure about. The path and opening lines are in
   [Design topics](design/README.md). Open questions do not block it: plan on the assumption each
   question states.
6. Commit and push, then open a pull request to `main` on GitHub:

   ```
   git add docs/design/<TOPIC>/README.md docs/agent/
   git commit -m "docs(<area>): claim the topic and add the plan" -m "Backlog: none (plan)"
   git push -u origin feature/<topic>
   ```

Code starts when the reviewer has merged that pull request.

## Every change

1. Work on `feature/<topic>`; commit under your own name, since the report lists who did what.
2. A change carries its tests, the pages it makes false and its changelog line. Delete the
   backlog row you finish, in the same commit.
3. `python -m tools check` passes.
4. Open a pull request. The reviewer merges.

The subject is `type(scope): sentence`, as `skills/commits/SKILL.md` describes. The last line is
`Backlog: B-<n>` or `Backlog: none (<reason>)`.

An interface in `protocol`, `game` or `ports` is shared: change it only in its own pull request,
saying who is affected. Questions for the course assistant go through the reviewer.
