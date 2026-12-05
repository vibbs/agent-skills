# Dead code sweep: orderkit

2026-12-05 · commit `654a35c` · mode: apply

Branch: `cleanup/dead-code-2026-12-05`, from `main` at `654a35c`; not pushed.

| Removed | Kept | Needs a person | Dropped | Next batch |
|---|---|---|---|---|
| 3 | 5 | 0 | 0 | 0 |

## Checks

| Command | Before | After |
|---|---|---|
| `python3 -m unittest discover -s tests` | pass (6 tests, OK) | pass (6 tests, OK) |

The tests were also run after each group (imports, private symbols, files) and passed each time. This is the README's test command. The project has no type checker, linter or build step configured (looked in `pyproject.toml`, the README, and for a `Makefile`, `tox.ini`, `justfile` and CI workflows).

Found with: `uvx ruff check --select F401,F841 --no-fix --no-cache .` and `uvx vulture . --min-confidence 60 --exclude '*_pb2.py,.venv,build,_generated'`, then `git grep` for whole files and for confirmation. Generated code under `orderkit/_generated/` was excluded and not examined. Both tools were run again after the removals and raised nothing new.

## Removed

### 1. Unused imports in `orderkit/pricing.py`

- **What:** `import os` and `from decimal import Decimal`, `orderkit/pricing.py:1-2`, plus the blank line that separated them from the next import (3 lines)
- **Evidence:** `git grep -nw os` over all tracked files: 1 match, the import at `orderkit/pricing.py:1`. `git grep -nw Decimal` over all tracked files: 1 match, the import at `orderkit/pricing.py:2`. Both also reported by ruff (F401).
- **Also checked:** standard-library modules with no import-time registration; neither is used in a string annotation or type comment; `pricing.py` is not an `__init__.py` and neither name is re-exported.
- **Note:** revert alone with `git revert 89adfa8`.
- **Commit:** `89adfa8`

### 2. Unused function `_legacy_round` in `orderkit/pricing.py`

- **What:** `_legacy_round`, `orderkit/pricing.py:20-25`, plus the two blank lines after it (8 lines)
- **Evidence:** `git grep -nw _legacy_round` over all tracked files: 1 match, the definition at `orderkit/pricing.py:20`.
- **Also checked:** the only by-name lookups in the repository are `getattr(handlers, f"handle_{event}")` at `orderkit/dispatch.py:7`, which looks only in `orderkit.handlers` for `handle_*` names, and `orderkit/loader.py:13-14`, which loads the `module:Class` named in `config/plugins.yaml` (`orderkit.exporters:CsvExporter`). Neither reaches a private function in `pricing.py`. It is not in `__all__` and has a leading underscore, so it is not public API.
- **Note:** its comment says it rounded to the nearest 5 cents "for the old cash-only checkout". That describes what the code was for and is not a keep marker, so it was removed; if something outside this repository still calls this private function, revert with `git revert 9bbee6e`.
- **Commit:** `9bbee6e`

### 3. Unused file `orderkit/_compat.py`

- **What:** the whole file `orderkit/_compat.py:1-9`, holding `cents_from_float` and `upgrade_items` (9 lines)
- **Evidence:** `git grep -nF '_compat'` over all tracked files: 0 matches, so nothing imports or names the file. `git grep -nw upgrade_items`: 1 match, the definition at `orderkit/_compat.py:8`. `git grep -nw cents_from_float`: 2 matches, the definition at `orderkit/_compat.py:4` and its one call at `orderkit/_compat.py:9`, inside `upgrade_items`.
- **Also checked:** not imported in `orderkit/__init__.py` and not in `__all__`; no `scripts` or `entry-points` in `pyproject.toml`; no folder scan (`listdir`, `glob`, `iter_modules`) anywhere in the repository. `orderkit/loader.py:13` can import any module a config file names, but the only config in the repository names `orderkit.exporters`, and the loader calls what it finds with no arguments, which neither function here accepts.
- **Note:** the leading underscore makes this module private, but its docstring says it holds "helpers for the 0.1 order format, which stored prices as floats". If users upgrading old data were ever told to import `orderkit._compat`, this is the one removal to look at twice. Revert alone with `git revert 9cef69b`.
- **Commit:** `9cef69b`

## Kept: looks dead but isn't

- `_debug_dump`, `orderkit/pricing.py:28`: marked to keep. The comment on its definition line reads `# keep: called by hand from the REPL when debugging`.
- `handle_created`, `handle_cancelled`, `handle_refunded`, `orderkit/handlers.py:4`, `:9`, `:14`: reached by name at run time. `orderkit/dispatch.py:7` does `getattr(handlers, f"handle_{event}", None)`, so every `handle_*` function in that module is reachable (and `tests/test_dispatch.py:10` exercises all three). They are also public names of a published library.
- `CsvExporter`, `orderkit/exporters.py:7`: named in config. `config/plugins.yaml:2` has `exporter: orderkit.exporters:CsvExporter`, which `orderkit/loader.py:13-14` imports and builds. Also a public name of a published library.

## Needs a person

None.

## Dropped: checks failed

None.

## Next batch

None.

## Noticed, not changed

- `orderkit/_generated/schema_pb2.py` is generated code that nothing in the repository imports (`git grep -nF schema_pb2`: 0 matches). Generated code is never changed by this sweep; whether the package still needs it is a question for whoever owns `schema/order.proto`.

## Pull request

**Title:** chore: remove dead code

```
Removes 3 items of dead code (20 lines): two unused imports, one unused private
function and one unused private module. Deletions only.

| Command | Before | After |
|---|---|---|
| `python3 -m unittest discover -s tests` | pass (6 tests, OK) | pass (6 tests, OK) |

Removed (searches run at 654a35c over all tracked files):

1. `import os` and `from decimal import Decimal` in `orderkit/pricing.py`:
   `git grep -nw os` and `git grep -nw Decimal` each find 1 match, the import itself.
2. `_legacy_round` in `orderkit/pricing.py`: `git grep -nw _legacy_round` finds
   1 match, the definition.
3. `orderkit/_compat.py`: `git grep -nF '_compat'` finds 0 matches; its two functions
   are referenced only inside the file. It held helpers for the 0.1 order format, so
   check that nobody outside the repository was told to import this private module.

Nothing public, generated or dynamically reached was touched; 5 items that look unused
were kept (the three `handle_*` functions reached through `getattr` in `dispatch.py`,
`CsvExporter` named in `config/plugins.yaml`, and `_debug_dump`, which is marked
`# keep`). Each item is its own commit and can be reverted alone.
```
