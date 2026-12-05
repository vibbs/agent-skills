# Cleanup contract

The rules every cleanup skill in this family follows. This skill carries its own copy so
it works when installed alone.

## 1. Baseline before any change

- Find and run the project's own checks: tests, type checker, linter, build. Record each
  command and its result.
- If the baseline fails, can't be run, or the project has no tests, switch to
  **report-only mode**: write the findings, change nothing, and say why.
- If the project has tests but a whole part of it has none, changes in that part are
  left for a person: nothing would notice if they broke something.
- Work on a new branch from a clean tree, created only once the baseline has passed.
  Never on the default branch. If the tree has uncommitted changes, stop and ask; never
  stash, commit or discard someone's work.
- Outside a git repository nothing can be reverted, so the run is report-only.

## 2. One kind of change, small

- One skill makes one kind of change in a run. No drive-by fixes, formatting or renames.
- Size cap for a run: about 300 changed lines or 15 files, whichever comes first. The
  rest goes in the report as "Next batch".
- Each item can be reverted on its own. One commit per item.

## 3. Evidence for every change

Each item in the report carries:

- the `file:line` of what changed
- why it qualifies: the search that was run, where it looked and what it found
- the commit the check was made at

## 4. Never touch

- **Public API of a published package:** anything a consumer outside the repository can
  import. That includes names in an exports map, `__all__`, a public index file
  (`index.ts`, `lib.rs`, `mod.rs` re-exports), `pub` items of a library crate, exported
  identifiers of a Go module others import, and documented entry points and CLI
  commands.
- **Generated code,** vendored code and migrations.
- **Lock files.**
- **Code reached without its name appearing:** reflection, dynamic imports, string-based
  routing, dependency-injection containers, decorators that register handlers,
  serialisers, and files a framework finds by where they are or what they're called.
- **Anything the project marks to keep:** a `keep` comment, `@public`, `@api`,
  `# noqa` or `eslint-disable` with a reason, `#[allow(dead_code)]`, a
  `// nolint:unused`, or an ignore list in the dead-code tool's own config.
- **Tests,** except deleting an unused import inside a test file.

## 5. The tests decide

- Re-run the same baseline checks after the change.
- If anything fails, **drop that item**. Never edit a test, a config or other code to
  make a cleanup pass.
- Behaviour must be unchanged. A cleanup that needs a behaviour change is a finding for
  a person, not a cleanup.

## 6. Output

In the user's project:

- `<skill-name>-report.md` at the project root: what changed, what was kept and why,
  what needs a person, what is left for next time, the check results before and after,
  and the commit checked.
- A pull request title and description, ready to paste, at the end of the report.

The skill doesn't push or open a pull request unless the user asks. A scheduled run that
was set up to open a pull request counts as asking.
