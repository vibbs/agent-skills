# Dead code sweep: notes-web

2026-12-05 · commit `6fbe982` · mode: apply

Branch: `cleanup/dead-code-2026-12-05`, from `main` at `6fbe982`; not pushed.

| Removed | Kept | Needs a person | Dropped | Next batch |
|---|---|---|---|---|
| 3 | 4 | 2 | 0 | 0 |

## Checks

| Command | Before | After |
|---|---|---|
| `npm test` | pass (7 tests, 0 fail) | pass (7 tests, 0 fail) |

`npm test` (`node --test`) was also run after each of the three removals; 7 of 7 passed each time. The project has no type checker, linter or build step (looked in `package.json` scripts and the README; there is no Makefile or CI workflow).

Found with: `npx --yes knip --no-progress` (no config in the project, so it guessed the entry points), then plain search for unused imports (`git grep -nE '^import '`, each imported name checked with `git grep -nw <name>`). Detection was run again after the removals and raised nothing new.

## Removed

### 1. Unused import `readFile` in `src/notes.js`

- **What:** `import { readFile } from 'node:fs/promises';`, `src/notes.js:1` (1 line)
- **Evidence:** `git grep -nw readFile` over all tracked files: 1 match, the import itself
- **Also checked:** `node:fs/promises` is a Node built-in with no import-time side effect; no name is built at run time from it
- **Note:** revert alone with `git revert f4ccca5`
- **Commit:** `f4ccca5`

### 2. Unused export `exportNotesAsXml` in `src/notes.js`

- **What:** function `exportNotesAsXml`, `src/notes.js:16` (5 lines: 4 of code and the blank line after it)
- **Evidence:** `git grep -nw exportNotesAsXml` over all tracked files: 1 match, the definition. Also flagged by knip as an unused export.
- **Also checked:** `package.json` has `"private": true` and no `exports`, `main` or `module`, so this is an application export, not public API. The two dynamic imports in the repo (`src/router.js:13`, `src/theme.js:3`) only call `.default` of what they load and never load `src/notes.js`; no property is looked up by string anywhere. No keep marker.
- **Note:** revert alone with `git revert a346f65`
- **Commit:** `a346f65`

### 3. Unused file `src/old-sync.js`

- **What:** the whole file `src/old-sync.js:1` (16 lines), holding `pushNotes`, `pullNotes` and the constant `ENDPOINT`
- **Evidence:** `git grep -nF 'old-sync'` over all tracked files: 0 matches. `git grep -nw pushNotes` and `git grep -nw pullNotes`: 1 match each, the definition. `git grep -nw ENDPOINT`: 3 matches, all inside the file. Also flagged by knip as an unused file.
- **Also checked:** not named in `package.json` scripts or the README; not a test. `src/router.js:13` imports only from `pages/`, and its name check `^[\w/-]+$` at `src/router.js:10` allows no dots, so it cannot leave that folder. `src/theme.js:3` imports `./themes/${name}.js`; the file is not in `src/themes/`.
- **Note:** the header comment says the service it talked to "was shut down"; that describes the code and is not a keep marker. One caveat: `loadTheme` takes its name from the `THEME` environment variable unchecked (`pages/index.js:5`), so `THEME=../old-sync` would in principle have loaded this file. It has no default export, so that would never have given a working theme; treated as not a real route. Revert alone with `git revert 3e5486f`.
- **Commit:** `3e5486f`

## Kept: looks dead but isn't

Found by location (the project's own router), flagged by knip as unused files:

- `pages/about.js`, `pages/about.js:1`: served by file name through the dynamic import at `src/router.js:13` (`/about`); exercised by `test/router.test.js:6` and documented at `README.md:6`.
- `pages/api/health.js`, `pages/api/health.js:1`: same route, `src/router.js:13` (`/api/health`); exercised by `test/router.test.js:12`, documented at `README.md:7`.

Loaded by a name built at run time with a fixed folder, flagged by knip as unused files:

- `src/themes/dark.js`, `src/themes/dark.js:1`: reached by `import(\`./themes/${name}.js\`)` at `src/theme.js:3`, with the name coming from `process.env.THEME` at `pages/index.js:5`. Nothing mentions "dark" by name, which is why it looks unused.
- `src/themes/light.js`, `src/themes/light.js:1`: same import at `src/theme.js:3`; it is the default theme (`src/theme.js:2`).

## Needs a person

- `slugify`, `src/format.js:5`: Is `slugify` still wanted? Only `test/format.test.js:3` and `:10` use it; nothing in `src/` or `pages/` does. Removing it would mean removing its test.
- `clearNotes`, `src/notes.js:21`: Is this meant to stay as a test helper? Its only use is the `beforeEach` in `test/notes.test.js:5`; it looks like a reset function that exists for the tests, so it was left.

## Dropped: checks failed

None.

## Next batch

None.

## Noticed, not changed

- `loadTheme` (`src/theme.js:3`) puts the `THEME` environment variable into an import path without checking it, so it can load files outside `src/themes/`.
- No comments or docs mention the removed code, so nothing is left stale.

## Pull request

**Title:** chore: remove dead code

```
Removes 3 pieces of dead code: one unused import, one unused export and one unused file (22 lines deleted in 2 files, one commit each).

| Command | Before | After |
|---|---|---|
| `npm test` | pass (7 tests, 0 fail) | pass (7 tests, 0 fail) |

Removed:

- `readFile` import, `src/notes.js:1`. `git grep -nw readFile` over all tracked files: 1 match, the import itself. (f4ccca5)
- `exportNotesAsXml`, `src/notes.js:16`. `git grep -nw exportNotesAsXml` over all tracked files: 1 match, the definition. (a346f65)
- `src/old-sync.js`, whole file. `git grep -nF 'old-sync'` over all tracked files: 0 matches; `pushNotes` and `pullNotes` match only their definitions. (3e5486f)

Nothing public, generated or dynamically reached was touched: 4 files that a tool flagged were kept (the two pages served by file name and the two themes loaded by name). Two functions used only by tests (`slugify`, `clearNotes`) were left for a decision.
```
