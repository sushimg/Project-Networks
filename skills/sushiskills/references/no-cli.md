# Not every project has a CLI

Read this when a repository has no command line of its own and a rule asks for one.

A command line of its own is for a complex project: several modules, its own toolchain, a runtime
search path to set up. A web application driven by its package manager, or a project driven by an
editor, does not need one, and none is built for it. Then:

- Build, test and run go through the project's own scripts, and nothing is called behind them.
- The backlog, the design and the checks are reached as the repository's `AGENTS.md` says.

Adding a command line to a project that has none is the owner's decision.
