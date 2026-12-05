# Finding candidates

How to build the candidate list for each language. Everything here produces
**candidates**. Nothing is removed until it passes the confirmation in step 4 of the
workflow.

## Which tool to use

In this order:

1. **The tool the project already uses.** Look for its config or a script that runs it
   (`knip.json`, a `knip` key in `package.json`, `[tool.vulture]` or `[tool.ruff]` in
   `pyproject.toml`, `.golangci.yml`, a `lint` or `deadcode` script). Run it the way the
   project does. Its ignore lists are the project saying "keep this"; respect them.
2. **A tool that runs without being added to the project** (`npx`, `uvx`, `go run`,
   `cargo`). This downloads the tool to the user's cache, not into the project. If the
   agent normally asks before running commands or using the network, ask once; in an
   unattended run that hasn't been allowed network use, go straight to plain search.
3. **Plain search** (the last section). Slower, but it works for any language and needs
   nothing installed.

Never add a dependency, a config file or an ignore comment to the project to make a
tool work. Some tools write a cache folder into the project (`.ruff_cache`, `.knip`):
turn that off where the command allows, and delete anything a tool leaves behind.

Each tool covers only part of the job. The "Finds" column says which part; use search
for the rest. In particular, check unused imports by search whenever no tool in the
table for that language reports them.

If a tool errors or can't parse the project, note that in the report and fall back to
search. Don't spend the run fixing tooling.

## TypeScript and JavaScript

| What | Command | Finds |
|---|---|---|
| Unused files, exports, types | `npx knip` | whole files, exports, class members |
| Unused locals and imports | `npx tsc --noEmit --noUnusedLocals --noUnusedParameters` | locals, imports, parameters (TypeScript projects only) |
| Unused imports and variables | the project's ESLint, with `no-unused-vars` or `@typescript-eslint/no-unused-vars` | imports, variables |
| Unused exports, older projects | `npx ts-prune` | exports (use if `knip` can't run) |

Reading the output:

- `knip` needs to know the entry points. With no config it guesses, and it will report
  as unused any file that is loaded by name or by location. If it flags files you can
  see are routes, pages, plugins or scripts, treat its file list as weak: every file on
  it still goes through the full confirmation, and most will be "keep".
- `knip` does not report unused imports inside a file, and it counts a use in a test as
  a use. Cover imports with ESLint, `tsc` or search.
- Unused **parameters** are not candidates. Removing one changes a signature.
- An export flagged in a package that has `"private": true` and no `exports`, `main` or
  `module` field is an application export and can be a candidate. In anything
  published, exports are public API: keep them.
- Type-only exports and `.d.ts` files: leave them unless the type is also unused inside
  an application.

## Python

| What | Command | Finds |
|---|---|---|
| Unused imports and locals | `uvx ruff check --select F401,F841 --no-fix --no-cache .` | imports (F401), local variables (F841) |
| Unused functions, classes, attributes | `uvx vulture . --min-confidence 60 --exclude '*_pb2.py,.venv,build'` (exclude the generated and vendored paths this project has) | functions, classes, methods, variables, unreachable code |

Reading the output:

- `vulture` counts a use in a test as a use, so it won't raise code that only tests
  call.
- `vulture` reports a confidence. 100% is unreachable code or an unused import; 60% is
  "no reference found by name", which is exactly the case where dynamic access hides.
  Treat everything under 100% as needing the full confirmation.
- F401 in an `__init__.py` is usually a re-export, not an unused import. Keep it unless
  the name is also absent from `__all__` and from every import in the repo.
- An import used only in a type comment, a string annotation or under
  `if TYPE_CHECKING:` is in use.
- An import with a side effect (registering a plugin, a model, a signal handler, a
  codec) is in use even though its name never appears. If the module being imported
  runs code at import time that registers something, keep the import.

## Go

| What | Command | Finds |
|---|---|---|
| Unreachable functions | `go run golang.org/x/tools/cmd/deadcode@latest ./...` | functions not reachable from any `main` |
| Unused identifiers | `staticcheck -checks U1000 ./...` or `golangci-lint run --enable-only unused` | unexported functions, types, fields, constants |
| Unused imports | `go build ./...` or `go vet ./...` | the compiler already rejects these |

Reading the output:

- `deadcode` starts from `main` packages. In a library with no `main`, run it with
  `-test` so tests count as entry points, and treat every exported identifier as public
  API.
- Methods that satisfy an interface are used through the interface. Check for the
  interface before trusting a report on a method.
- Functions referenced from `//go:linkname`, cgo exports, or `reflect` calls by name are
  in use.

## Rust

| What | Command | Finds |
|---|---|---|
| Dead code and unused imports | `cargo check --all-targets` (read the `dead_code`, `unused_imports`, `unused_variables` warnings) | private items, imports |

Reading the output:

- The compiler only warns about items that aren't `pub`. In a binary crate, `pub` items
  inside private modules are still reported; in a library crate, `pub` is public API.
- Run with `--all-targets` and, if the project uses them, `--all-features`. An item used
  only behind a feature flag or only on another platform (`#[cfg(...)]`) will look dead
  in a default build. Keep anything under a `cfg` you didn't build.
- `#[allow(dead_code)]` is a keep marker.

## Any language: plain search

For languages with no tool here, or when the tools can't run:

1. List the definitions. Use a symbol outline if the agent has one, otherwise search for
   the language's definition keywords (`def `, `function `, `class `, `func `, `fn `,
   `const `, `export `).
2. For each name, count whole-word matches across every tracked file
   (`git grep -nw <name>`). A name that appears only where it is defined is a candidate.
3. For imports, check each imported name against the rest of the same file.
4. For files, search for the module path, the file name without its extension, and the
   path as a string. A file nothing mentions is a candidate.

Short or common names (`get`, `run`, `id`, `Config`) match everywhere and prove
nothing either way. Search for them with their context (`\.run\(`, `import .* Config`)
or leave them for a person.

## Whole files

A file is a candidate only when all of these are true:

- nothing imports or requires it, by any path form (relative, absolute, alias)
- it is not an entry point: not named in `package.json` (`main`, `bin`, `exports`,
  `scripts`), `pyproject.toml` (`scripts`, `entry-points`), a `Dockerfile`, a
  `Procfile`, a CI workflow, a `Makefile` or a cron or task definition
- it is not found by a framework by its location or name (see
  `looks-dead-but-isnt.md`)
- it is not a test, a fixture, a migration, a script meant to be run by hand, or
  documentation

When a whole file goes, check for a test file that tests only it. Don't delete the test;
list the pair under "Needs a person".
