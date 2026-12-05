# Report format

Write `dead-code-sweep-report.md` at the project root, in this order. Keep every
section heading even when it is empty, and write "None." under it, so a reader can see
it was considered.

In report-only mode: "Removed" becomes "Would remove" in the heading and in the counts
table, items have no commit, the "After" column says "not run", and "Dropped" is always
"None.".

Line numbers everywhere in the report are the ones at the starting commit, before
anything was removed.

## Template

````markdown
# Dead code sweep: <project name>

<YYYY-MM-DD> · commit `<short hash>` (outside git: `commit: none`) · mode: <apply | report-only>

<Report-only runs: one line saying why, and what would let an apply run go ahead.>
<Apply runs: "Branch: `<name>`, from `<base branch>` at `<short hash>`; not pushed.">

| Removed | Kept | Needs a person | Dropped | Next batch |
|---|---|---|---|---|
| <n> | <n> | <n> | <n> | <n> |

## Checks

| Command | Before | After |
|---|---|---|
| `<command>` | pass (<detail>) | pass (<detail>) |

Found with: <tools run, or "plain search">. <Any tool that failed, in one line.>

## Removed

### 1. <what> in `<file>`

- **What:** <the symbol, import or file>, `<file>:<line>` (<n> lines)
- **Evidence:** `<the search run>` over <where>: <what it found>
- **Also checked:** <the dynamic routes ruled out, in a few words>
- **Note:** <optional: a caveat the reviewer should know, and how to revert this item alone>
- **Commit:** `<short hash>`

## Kept: looks dead but isn't

- `<name>`, `<file>:<line>`: <the reason, with the `file:line` that reaches it>

## Needs a person

- `<name>`, `<file>:<line>`: <what is unclear, and the question to answer>

## Dropped: checks failed

- `<name>`, `<file>:<line>`: removed, then `<command>` failed with <one line>. Put back.

## Next batch

- `<name>`, `<file>:<line>`: confirmed dead, left out by the size cap.

## Noticed, not changed

- <stale comments that mention removed code, other cleanup seen on the way>

## Pull request

**Title:** <title>

```
<description>
```
````

## Rules for each part

**Header.** The project name comes from the manifest or the folder. The commit is the
one the run started from. Outside git, write `commit: none`.

**Counts.** Count items, not lines. An item is one symbol, one file, or one file's
unused imports. A generated or vendored file that a tool flagged counts once under
"Kept", however many names in it were flagged.

**Checks.** One row per command that was run, exactly as it was run. Give the detail
the tool printed ("14 tests", "0 errors"). "After" is the final run; if the checks
were also run after each group, say so in one line under the table. A check the project
has but that couldn't be run gets a row saying why. If the project has no checks at
all, write one row with `none found` as the command, where you looked in the "Before"
column, and "not run" under "After".

The dead-code tools are not checks. They go on the "Found with" line, as the exact
commands run.

**Removed.** Order: imports, private symbols, exports, files; within each, by path. The
line count is every line the removal deletes, separating blank lines included. The
evidence line must let a reviewer repeat the search and get the same answer. "No
references found" alone is not evidence; "`git grep -nw _legacy_round` over all tracked
files: 1 match, the definition" is.

**Kept.** Every candidate a tool raised, or that a search for unreferenced names
raised, that turned out to be in use. Not every name you searched: an import that is
plainly used, or a file no tool flagged, doesn't belong here. A generated file you
excluded from the tools isn't listed either. This
section is as much the point as "Removed": it shows the reviewer what was looked at,
and it stops the next run from spending time on the same names. Group by reason when
several items share one. Generated and vendored files a tool flagged get one line per
file.

**Needs a person.** Phrase each as a question someone can answer in a line: "Is
`slugify` still wanted? Only `test/format.test.js` uses it."

**Next batch.** Only items that passed confirmation. The next run still re-checks them.

**Noticed, not changed.** Short. Things for another pass or another skill: a comment
that now describes code that's gone, a dependency that looks unused, near-duplicate
helpers. One line each, no fixing.

**Pull request.** Title in the project's commit or PR style if a contributing guide
states one or `git log` shows a consistent one over several commits; otherwise
`chore: remove dead code`. The description has: one sentence on what was removed and how many items; the checks table; the list of
removed items with their evidence line; and one line pointing out that nothing public,
generated or dynamically reached was touched, with the count of items kept. In
report-only mode, write "No pull request: nothing was changed." instead.

## Tone

Plain. No scolding about the state of the code and no selling of the cleanup. A
reviewer should be able to approve from the report alone.
