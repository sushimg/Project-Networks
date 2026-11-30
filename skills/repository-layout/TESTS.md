# Test tree

Read from the `repository-layout` skill before adding a test, a test folder or a test program.

`tests/` has the same folder structure as the source: a test's path follows from the path of what
it tests, and the path of what it tests follows from the test's path. For
`include/Acme/vision/detector.hpp` the test is `tests/vision/test_detector.cpp`.
This structure is called the mirror.

## The mirror

A unit is a public C++ header, or a Python or TypeScript source file. Each unit has one test file,
at the path its owner's folders give it under `tests/`. No unit is exempt, and no checker keeps a
list of units it skips; `testing` says how a hard unit is tested.

| Repository | Unit | Test |
| --- | --- | --- |
| One module | `include/<Project>/<area>/<name>.hpp` | `tests/<area>/test_<name>.cpp` |
| Many modules | `modules/<tier>/<module>/include/<Project>/<module>/<name>.hpp` | `tests/<tier>/<module>/test_<name>.cpp` |
| Application | `applications/<app>/<path>/<name>.hpp` | `tests/applications/<app>/<path>/test_<name>.cpp` |
| Python | `source/<package>/<area>/<name>.py` | `tests/<area>/test_<name>.py` |
| TypeScript | `source/<area>/<name>.ts` | `tests/<area>/<name>.test.ts` |

A header under `include/<Project>/<tier>/<module>/` (see Names in `SKILL.md`) mirrors to the same
`tests/<tier>/<module>/test_<name>.cpp`.

A game-engine project mirrors under the engine's own test folder; the layout skill named for the engine gives that tree.

A test file is named for what it is of: `test_<name>`, and a benchmark `benchmark_<name>`.
TypeScript keeps `<name>.test.ts`, the name vitest finds without configuration.

A unit whose tests do not fit one file, such as a facade every scenario of its module runs
through, keeps them in a folder named like its test file without the suffix:
`tests/<tier>/<module>/test_<name>/`, one `test_<aspect>.cpp` per behaviour it checks. The folder
takes the place of the unit's test file. A unit has the file or the folder, never both.

A Python or TypeScript module is mirrored the same way under `tests/<tier>/<module>/`. A header
with no area, such as an umbrella at the include root (see Names in `SKILL.md`), has its test
directly under the owner's folder: `tests/<tier>/umbrella/test_Acme.cpp` for `Acme/Acme.hpp`.

- A package's entry, `__main__.py`, is tested by `test_main.py`.
- A private header under `source/`, any other Python file whose name starts with `_`, `__init__.py`
  and `index.ts` have no test file of their own. They are tested through the public unit that uses
  them, and no test includes a header under `source/`.
- A test that crosses modules belongs to the highest-tier module it uses, in the test file of the
  unit whose behaviour it checks. A module never depends on a higher tier, so every such test
  has one owner.
- A module split out of an area of a one-module repository takes its tests with it:
  `tests/<area>/` becomes `tests/<tier>/<area>/`, file names unchanged.

## What else is in the tree

| Path | Holds |
| --- | --- |
| `tests/<owner>/fixtures/<name>/` | Input data of the tests in `<name>`'s test file |
| `tests/<owner>/goldens/<name>/` | Reference outputs those tests compare against; see `testing` |
| `tests/<owner>/benchmark_<name>.cpp` | The benchmark of a unit, built into the module's benchmark program |
| `tests/<owner>/compile_<name>.cpp` | The compile-only check of a header with no runtime promise, in place of its test file; see `testing` |
| `tests/package/` | An out-of-tree consumer that builds against the installed package |
| `tests/support/` | The helpers every test program shares, such as `tolerance.hpp` and the fixture base, in a target only the tests link; see `testing` |
| `tests/<owner>/<name>.hpp` | A helper that only the tests of this owner share; see below |
| `tests/<owner>/README.md` | Notes the tests of one owner share, with a row per helper |

No other folder is under `tests/`: no `unit/`, `integration/`, `regression/`, `common/` or
scenario folder. Code that the tests of several modules share is a module of its own, mirrored
like any other. It is an internal module (see `INTERNAL_MODULES.md`), named by module rule 1 in
`SKILL.md`, and each part is in the lowest tier its dependencies allow.

A helper that only the tests of one owner share is in that owner's test folder. Its name says
what it does, never `test_*`, `helpers` or another name module rule 1 rules out, and the folder's
README has a row for it. Once a test of another owner includes it, it is shared by several
modules and becomes a module of its own, as the paragraph above says.

`cli/` is packaged and `tools/` is copied, so their tests stay inside them: `cli/tests/`
mirrors `cli/` by the same table, and `tools/tests/` holds the checker tests.

## Sizes are labels

A test's size is a label on the test, registered with the test framework and the build, never a
folder. Where the repository's test command can select, it runs a label or a unit, as `AGENTS.md` says. The
labels and what each allows are in `testing`.

## Programs

- Each module, and each application with tests, builds one test program, through the same build
  function, so every program is linked, labelled and placed the same way.
- A module's test may include the library's umbrella header: it is what a consumer includes. A
  test that includes a higher-tier module's header belongs to that module.
- The umbrella header includes every public header, so a header that lacks one of its own
  includes still compiles when reached through it. The module's sources, compiled with the
  include roots the module declared, expose that, so a header-only module's test of each header
  includes that header first.
