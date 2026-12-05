---
name: dead-code-sweep
description: >-
  Find and remove dead code in small, reviewable steps: unused imports, unreferenced
  private functions, unused exports inside an application, and whole unused files. Every
  removal carries the search that found no references, the project's own tests must pass
  before and after, and anything reached dynamically, exported publicly, generated or
  marked to keep is left alone and listed. Writes dead-code-sweep-report.md with what
  was removed, what was kept and why, and a ready-to-paste pull request description. Use
  when the user asks to 'remove dead code', 'clean up unused code', 'find unused
  functions', 'delete unused imports', 'what code is never called?', 'prune this
  codebase', or wants a recurring cleanup pass over code that agents have been writing.
compatibility: Needs a shell to run the project's own checks. Git is needed to remove anything; without it the skill only reports.
metadata:
  version: "0.1.0"
---

# Dead Code Sweep

Removes code that nothing reaches, and nothing else. Agents write code quickly and leave
the old versions behind; the next agent reads that dead code, assumes it is live, and
builds on it. This skill clears it out in steps small enough to review and revert.

It does **one kind of change**: deleting code that has no references. It does not
refactor, rename, reformat, merge duplicates, remove dependencies, or fix anything it
notices on the way. Those go in the report for a person or another skill.

Three rules shape everything below:

1. **A tool's output is a list of candidates, never a verdict.** Each candidate is
   confirmed by a search across the whole repository before it is removed.
2. **The project's tests decide.** They must pass before the sweep starts and after
   every batch. If they can't judge, nothing is removed.
3. **When in doubt, keep it and say so.** A dead function left in place costs little.
   A live one removed costs an outage.

## Reference files: when to read each

| File | Read it |
|---|---|
| `references/cleanup-contract.md` | at step 1, in full, before anything else |
| `references/detection.md` | at step 3, for the tools and searches for this project's languages |
| `references/looks-dead-but-isnt.md` | at step 4, in full, before confirming any candidate |
| `references/report-format.md` | at step 6, before writing the report |

## Modes

- **Apply:** remove what is confirmed dead, commit it on a new branch, write the report.
- **Report-only:** change nothing; write the report with what *would* be removed.

Pick the mode from the request. "Find", "list", "what is unused?" → report-only.
"Remove", "clean up", "delete", "prune", or a scheduled cleanup run → apply. If it is
unclear, run report-only and end by asking whether to apply.

Apply mode falls back to report-only for the whole run, with the reason in the report,
when any of these is true. Steps 1 and 2 are where you find out:

- the project is not a git repository (nothing could be reverted)
- the working tree has uncommitted changes (stop and ask; never stash or commit them)
- the baseline checks fail, or can't be run
- the project has no tests

**Unattended runs.** Some steps say to ask first. When there is nobody to ask (a
scheduled run, or the user said not to be interrupted), don't stop: take the cautious
branch, which is always named next to the question, and say in the report that you did.

## Workflow: follow in order

### 1. Read the contract and set up

Read `references/cleanup-contract.md`. Then record:

- today's date (`date +%F`)
- whether this is a git repository (`git rev-parse --is-inside-work-tree`). If it
  isn't: the run is report-only, the commit is `none`, and every `git grep` below
  becomes `grep -rnw <name> .` over the files not skipped in step 3.
  The run-time-name search in step 4 becomes `grep -rnE '<pattern>' .`.
- in git: the short commit (`git rev-parse --short HEAD`), the current branch, and
  whether the tree is clean (`git status --porcelain` prints nothing). A dirty tree
  makes the run report-only; in an interactive run, say so and ask whether the user
  wants to commit or stash first.
- a previous `dead-code-sweep-report.md` at the project root, if there is one. Its
  "Next batch" and "Kept" lists are hints for where to look. Re-check every one of them;
  never act on an old report's verdict.

Don't create a branch yet.

### 2. Run the baseline

Find the project's own checks: the test command, and the type checker, linter and build
if it has them. Look in `package.json` scripts, `Makefile`, `justfile`, `pyproject.toml`,
`tox.ini`, `Cargo.toml`, `go.mod`, CI workflow files and the README. Use the commands the
project uses; don't invent stricter ones.

Run them and record each command with its result. Don't install anything new into the
project to do it. If dependencies aren't installed and installing them is the project's
normal setup step (`npm ci`, `uv sync`), ask before running it; unattended, run it only
if it changes no tracked file, and otherwise go report-only.

- A check fails here: that is not yours to fix. The run is report-only; say which check
  failed.
- The project has no tests at all: the run is report-only. Candidates still get their
  normal verdicts in step 4, so the report shows what would be removed.
- A check leaves untracked files behind (`__pycache__`, a coverage folder) because the
  project doesn't ignore them: delete what the check created, here and after every
  re-run in step 5, so the tree stays clean. Don't change the command or `.gitignore`.
- The project has tests, but a whole part of it has none (a package or app in a
  monorepo, a `scripts/` folder): the run can go ahead, and candidates in the untested
  part get the verdict "needs a person" in step 4, because nothing would notice if
  removing them broke something.

### 3. Collect candidates

Read `references/detection.md` and follow it for each language in the repo. In short:
use the dead-code tool the project already has configured, otherwise one that runs
without being added to the project, otherwise a plain symbol search.

**No single tool covers all four groups below.** After the tools have run, use search
for whatever they don't report: for example, `knip` finds unused files and exports but
not unused imports, and no Python tool here finds unused files. `detection.md` says
what each tool finds.

In an application, also search every exported or module-level definition for
references outside tests. The tools count a use in a test as a use, so code that only
tests call never shows up in their output.

Skip entirely: dependency and build folders (`node_modules`, `.venv`, `dist`, `build`,
`target`, `.next`, `out`, `coverage`), anything ignored by git, vendored code, generated
code, migrations and lock files. Tools often scan these anyway; exclude them on the
command line where the tool allows it, and otherwise ignore those lines of the output.

Leave the project as you found it: if a tool writes a cache or output folder into the
project (`.ruff_cache`, `.knip`), delete it before going on, and check
`git status --porcelain` is still empty.

Sort the candidates into four groups, safest first:

1. unused imports
2. unused private functions, methods, classes, constants and local variables
3. unused exports inside an application (never in a published library)
4. whole files that nothing imports, loads or runs

When every symbol in a file is a candidate and nothing imports the file, that is one
group-4 item (the file), not several group-2 items.

### 4. Confirm each candidate

Read `references/looks-dead-but-isnt.md` in full first. Then, once for the repository,
search for the ways it builds names at run time and note each place you find:

```bash
git grep -nE 'getattr\(|globals\(\)|importlib|__import__|import\(|require\([a-zA-Z_]|readdir|glob\(|listdir|iter_modules|reflect\.|forName'
```

Then, for every candidate:

1. **Search the whole repository for the name,** as a whole word, across every tracked
   file: code, tests, config, templates, scripts, CI files and docs:
   `git grep -nw <name>`. For a file candidate, search for the file name without its
   extension as a fixed string, which also catches every path form:
   `git grep -nF 'old-sync'`.
2. **Read every hit** other than the definition itself. A hit in a comment or a doc is
   not a reference, but note it: the comment will be stale once the code goes. A short
   or common name (`os`, `run`, `Config`) will hit prose and unrelated code; read the
   hits rather than counting them, or search with context (`\bos\.`, `import .*Config`).
3. **Check the ways code is reached without its name appearing,** from the checklist,
   against the places you noted above. If a name is built with a fixed prefix or folder
   (`handle_` + event, `./themes/` + name), everything matching that pattern is
   reachable.
4. **Decide:**

| Verdict | When | Goes in |
|---|---|---|
| **remove** | no references anywhere, no dynamic route to it, nothing on the never-touch list | Removed |
| **keep** | reached dynamically, public API, generated, framework convention, or marked to keep | Kept: looks dead but isn't |
| **needs a person** | in an application, referenced only by tests; or, in a project that has tests, in a part of it with none; or you can't tell whether a dynamic route reaches it; or removing it would need a behaviour or test change | Needs a person |

When two rules disagree, the one higher in this list wins:

1. On the never-touch list or marked to keep → keep.
2. Public API of a library → keep, even if only the tests use it. Don't list it as
   "needs a person"; it isn't a candidate.
3. Private to a library, or anything in an application that isn't an entry point: no
   references, no keep marker → remove, even if its name or docstring
   suggests it was once kept for compatibility. A deprecation note or a comment saying
   to keep it is a marker; a comment that only describes what the code does is not. Add
   a note for the reviewer when the removal has a caveat like this.
4. Still unsure → needs a person.

A dynamic import or lookup whose target comes from config or the environment, with no
fixed folder or prefix, could in theory load anything. That alone doesn't make
everything reachable. Ask whether the candidate could work as a target: does it have
the shape the loader uses (a default export, a class it can call with no arguments, a
`module:Class` form)? If it couldn't, remove it and say so in the item's note. If it
could, it needs a person.

Record the evidence as you go: the search you ran, where it looked, and what it found.
"No references" with no search behind it is not a verdict.

Removing a symbol can make other things unused: the imports only it used, a helper only
it called. Those are part of the same item if they are in the same file. Otherwise they
are new candidates, picked up by the second detection pass at the end of step 5.

### 5. Remove in batches, checking after each

**Report-only runs skip this step** and go to step 6.

Create the branch now, from the commit recorded in step 1:
`cleanup/dead-code-<YYYY-MM-DD>` (add `-2`, `-3` if it exists). Never work on the
default branch.

Work through the "remove" list one group at a time, in the order from step 3.

- **Stay under the size cap:** about 300 changed lines or 15 files in one run. When the
  next item would cross it, stop; the rest goes to "Next batch".
- **Delete only.** Remove the item's lines, the blank lines that only separated it from
  its neighbours, and whatever the removal leaves broken (an empty import block, a
  trailing comma). Nothing else: no reformatting, no reordering.
- **One commit per item,** where an item is one symbol, one file, or one file's unused
  imports. Message: `remove unused <what> from <where>`, or the project's own commit
  style if `git log` shows a consistent one over several commits. If the user asked for
  no commits, leave the changes in the working tree and say so.
- **After each group, re-run the baseline checks.** If one fails, find the item that
  caused it (revert items one at a time, newest first, re-running the check), drop that
  item, and list it under "Dropped: checks failed" with the failure. Never edit a test,
  a config or other code to make a removal pass.

When the groups are done, run detection once more (see the end of step 4) and take
anything new through steps 4 and 5 while the run is under the size cap. Then run the
full baseline a last time and record the results.

### 6. Write the report

Read `references/report-format.md` and write `dead-code-sweep-report.md` at the project
root. It replaces any earlier report. Don't commit it and don't add it to the cleanup
commits; it is for the person reviewing.

In a report-only run it lists what would be removed, says at the top why nothing was
changed, and says what would let an apply run go ahead (for example "add tests", or
"commit or stash your changes").

### 7. Hand over

Tell the user, in a few lines:

- **Apply run:** how many items were removed, kept and left for a person; the branch
  name; the check results before and after; where the report is.
- **Report-only run:** that nothing was changed and why; how many items would be
  removed; what would let an apply run go ahead; where the report is. If the run was
  report-only because the request was unclear, end by asking whether to apply.

Don't push and don't open a pull request unless the user asked. A scheduled run that was
set up to open a pull request counts as asking; open it as a draft.

## Non-negotiables

- Nothing is removed without a recorded search that found no references.
- Nothing is removed when the baseline fails, there are no tests to judge, the tree is
  dirty, or there is no git.
- The project is left as it was found apart from the cleanup commits and the report: no
  tool caches, no config, no stray files.
- Nothing on the never-touch list in `references/cleanup-contract.md` is changed.
- Tests, configs and unrelated code are never edited to make a removal pass.
- One kind of change: deletions of dead code. Anything else noticed goes in the report.
- No pushing, no pull request, no new dependencies, no changes to `.gitignore`, unless
  the user asks.
- Every report carries its date, its commit and the checks that were run.
