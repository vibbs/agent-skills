# dead-code-sweep

Finds and removes dead code in small, reviewable steps: unused imports, unreferenced
private functions, unused exports inside an application, and whole files nothing loads.

It does one kind of change, deletion of code nothing reaches, and it is deliberately
cautious about it:

- **Tools suggest, searches decide.** Output from `knip`, `vulture`, `ruff`, `deadcode`
  or the compiler is a list of candidates. Each one is confirmed by a search across
  every tracked file, config and templates included, before it is removed.
- **Your tests are the judge.** The project's own checks must pass before the sweep and
  after every batch. If a removal breaks one, that removal is dropped; tests are never
  edited to make it pass.
- **It keeps what only looks dead.** Handlers reached through `getattr` or a dynamic
  import, classes named in a config file, routes a framework finds by file name, a
  library's public exports, generated code and anything marked to keep are left alone
  and listed, with the line that reaches them.
- **Small and revertible.** One commit per item on a new branch, capped at about 300
  lines or 15 files a run. The rest waits for the next run.

If there are no tests, the checks already fail, the tree has uncommitted changes, or
the project isn't a git repository, it changes nothing and writes the report only.

It writes `dead-code-sweep-report.md` at the project root: what was removed and the
search behind each removal, what was kept and why, what needs a person, the check
results before and after, and a pull request description ready to paste. It doesn't
push or open a pull request unless you ask.

## Example invocation

> Remove the dead code in this project.

To look without changing anything:

> What code in here is never called?

## Example output

```
# Dead code sweep: orderkit

2026-12-05 · commit `7e1e61d` · mode: apply
Branch: cleanup/dead-code-2026-12-05

| Removed | Kept | Needs a person | Dropped | Next batch |
|---|---|---|---|---|
| 3 | 7 | 0 | 0 | 0 |

## Checks
| Command | Before | After |
|---|---|---|
| `python3 -m unittest discover -s tests` | pass (6 tests) | pass (6 tests) |

## Removed
### 2. `_legacy_round` in `orderkit/pricing.py`
- What: private function, orderkit/pricing.py:20 (6 lines)
- Evidence: `git grep -nw _legacy_round` over all tracked files: 1 match, the definition
- Commit: `3f9a2c1`

## Kept: looks dead but isn't
- `handle_created`, `handle_cancelled`, `handle_refunded`, orderkit/handlers.py:
  reached by `getattr(handlers, f"handle_{event}")` at orderkit/dispatch.py:7
- `CsvExporter`, orderkit/exporters.py:7: named in config/plugins.yaml:2
```

## Languages

Tool-assisted for TypeScript and JavaScript, Python, Go and Rust. Any other language
falls back to a symbol search, which is slower but needs nothing installed. The skill
uses a dead-code tool the project already has configured, or runs one through `npx`,
`uvx`, `go run` or `cargo` without adding it to the project.

## Bundled scripts

None. Nothing runs on install.
