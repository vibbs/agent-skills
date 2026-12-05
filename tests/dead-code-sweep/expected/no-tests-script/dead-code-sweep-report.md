# Dead code sweep: no-tests-script

2026-12-05 · commit: none · mode: report-only

Report-only: the folder is not a git repository (nothing could be reverted) and the project has no tests, so nothing was changed. An apply run can go ahead once the project is in git with a clean tree and has at least one test that passes.

| Would remove | Kept | Needs a person | Dropped | Next batch |
|---|---|---|---|---|
| 2 | 0 | 0 | 0 | 0 |

## Checks

| Command | Before | After |
|---|---|---|
| `none found` | no tests, type checker, linter or build; looked for `package.json`, `Makefile`, `justfile`, `pyproject.toml`, `tox.ini`, `Cargo.toml`, `go.mod`, CI workflow files and in `README.md` (the folder holds only `README.md` and `logtrim.py`) | not run |

Found with: `uvx ruff check --select F401,F841 --no-fix --no-cache .` and `uvx vulture . --min-confidence 60`, then `grep -rnw <name> .` for each name (no git, so `grep -rnw` stands in for `git grep -nw`). No tool failed.

## Would remove

### 1. Unused import `json` in `logtrim.py`

- **What:** `import json`, `logtrim.py:1` (1 line)
- **Evidence:** `grep -rnw json .` over every file in the folder (`logtrim.py`, `README.md`): 1 match, the import itself at `logtrim.py:1`. Also raised by ruff (F401) and vulture (90%).
- **Also checked:** `grep -rnE 'getattr\(|globals\(\)|importlib|__import__|import\(|require\([a-zA-Z_]|readdir|glob\(|listdir|iter_modules|reflect\.|forName' .` found nothing, so no names are built at run time; `json` is the standard-library module and registers nothing on import; no `# noqa` or keep comment; not a type-only use.

### 2. Unused private function `_parse_legacy` in `logtrim.py`

- **What:** `def _parse_legacy(line)`, `logtrim.py:13-18`, with the two blank lines after it at 19-20 (8 lines)
- **Evidence:** `grep -rnw _parse_legacy .` over every file in the folder (`logtrim.py`, `README.md`): 1 match, the definition at `logtrim.py:13`. Also raised by vulture (60%).
- **Also checked:** the same run-time-name search found nothing (no `getattr`, `globals()` or dynamic import); no decorator; no config, template or CI file exists to name it; the README documents only `python3 logtrim.py app.log`; leading underscore, so private; no `__all__`.
- **Note:** the comment inside it ("The old format put the level in square brackets at the start.") describes what the code was for and is not a keep marker. If logs in the old bracketed format still need handling, that is a reason to wire the function in, not to leave it uncalled. Removing it leaves nothing else unused: it uses no imports or helpers.

## Kept: looks dead but isn't

None.

## Needs a person

None.

## Dropped: checks failed

None.

## Next batch

None.

## Noticed, not changed

- The project has no tests; a small test for `keep()` would let a later run apply these removals.

## Pull request

No pull request: nothing was changed.
