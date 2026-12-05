# dead-code-sweep

Finds and removes dead code in small steps that the project's own tests have to pass.

## The problem

Agents write code quickly, and they leave the old versions behind: the helper that was
replaced, the import nothing uses any more, the file from an approach that was dropped.
Nobody makes time to clear it out, and it does more harm than taking up space. The next
agent to read the codebase can't tell dead code from live code, so it calls the old
helper, copies the abandoned pattern, and builds on something that was meant to be gone.

Asking an agent to "clean up the codebase" doesn't fix this. It rewrites things it
should leave alone, mixes five kinds of change in one diff, and deletes code that only
looked unused: a handler reached through a string lookup, a class named in a YAML file,
a route the framework finds by its file name. The diff is too big to review, so it is
either merged on trust or abandoned.

## How it solves it

The skill does one kind of change, deleting code that nothing reaches, under a contract
that makes each removal safe to review:

- **Tools suggest, searches decide.** `knip`, `vulture`, `ruff`, `deadcode` and compiler
  warnings produce candidates. Each candidate is then searched for across every tracked
  file, including config, templates and CI files, and checked against a list of the ways
  code is reached without being named.
- **The tests are the judge.** The project's own checks run before anything changes and
  again after every batch. If a removal breaks a check, the removal is dropped. A test is
  never edited to make a cleanup pass.
- **It reports what it kept.** Anything reached dynamically, exported from a published
  library, generated, found by framework convention or marked to keep is left alone and
  listed with the line that reaches it, so a reviewer can see it was considered.
- **Small and revertible.** Work happens on a new branch, one commit per item, capped at
  about 300 changed lines or 15 files a run. The rest is listed for the next run.
- **It stops when it can't be sure.** With no tests, failing checks, uncommitted changes
  or no git, it changes nothing and writes a report of what it would remove.

Every run writes `dead-code-sweep-report.md`: what was removed with the search behind
each removal, what was kept and why, what needs a person to decide, the check results
before and after, and a pull request description ready to paste.

## When to use it

Ask your agent to "remove the dead code", "clean up unused code", "delete unused
imports" or "what code in here is never called?". It suits codebases that agents have
been writing in for a while, and it is built to be run again and again: each run takes a
small batch and leaves the rest.

It doesn't merge duplicate helpers, remove unused dependencies, fix stale comments or
remove feature flags. It notes those in the report and leaves them.

## What the agent does

1. **Reads the cleanup contract** and records the commit it is starting from.
2. **Runs the project's own checks** to get a baseline. If they fail or there are no
   tests, it switches to report-only.
3. **Collects candidates** with the dead-code tool the project already uses, or one run
   through `npx`, `uvx`, `go run` or `cargo` without adding it to the project, or a
   plain search.
4. **Confirms each candidate** with a whole-repository search and the "looks dead but
   isn't" checklist, and gives it a verdict: remove, keep, or needs a person.
5. **Removes in batches,** safest first: unused imports, private symbols, application
   exports, whole files. It commits each item and re-runs the checks after each batch.
6. **Writes the report** and tells you the branch. It doesn't push or open a pull
   request unless you ask.

## Install

```bash
npx skills add vibbs/agent-skills --skill dead-code-sweep
```

Claude Code users can install the whole collection as a plugin instead; see the
[repository README](../../../README.md#install).

## Requirements

A shell, so the agent can run the project's checks, and git for anything to be removed.
Dead-code tools are optional: without them the skill falls back to search.

## Links

- [Skill source](../../../skills/operations/dead-code-sweep/)
- [Looks dead but isn't: the checklist](../../../skills/operations/dead-code-sweep/references/looks-dead-but-isnt.md)
- [Design notes for the cleanup skills](../../plans/cleanup-skills.md)
- [Catalog](../../catalog.md)
