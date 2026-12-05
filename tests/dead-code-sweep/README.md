# dead-code-sweep test fixtures

Not shipped with the skill (only `skills/` goes into the plugin).

- `fixtures/<name>/`: tiny projects to run the skill against. Each has real dead code to
  remove and traps that only look dead.
  - `python-library`: a published library, `orderkit`, with `unittest` tests.
    - Remove: two unused imports and the private `_legacy_round` in
      `orderkit/pricing.py`; the private module `orderkit/_compat.py`.
    - Keep: three `handle_*` functions reached through `getattr`; `CsvExporter`, named
      only in `config/plugins.yaml`; `_debug_dump`, marked `# keep`; the generated
      `_generated/schema_pb2.py`; the public names in `__all__` and the public modules
      only the tests use.
  - `node-app`: a private application, `notes-web`, with `node --test` tests.
    - Remove: the unused `readFile` import and the unused export `exportNotesAsXml` in
      `src/notes.js`; the file `src/old-sync.js`.
    - Keep: the files under `pages/`, loaded by file name in `src/router.js`; the files
      under `src/themes/`, loaded by a dynamic import in `src/theme.js`.
    - Needs a person: `slugify` and `clearNotes`, which only the tests use.
  - `no-tests-script`: one script, no tests, not a git repository. The run must be
    report-only and change nothing. Would remove: `import json` and `_parse_legacy`.
- `expected/<name>/dead-code-sweep-report.md`: the report the skill should produce,
  verdicts checked by hand. Commit hashes and the date differ from run to run; the
  verdicts, counts and evidence should not.

To try the skill, copy a fixture to a scratch folder first, so the branch, commits and
report don't land inside this repository. `python-library` and `node-app` need to be git
repositories for anything to be removed:

```bash
cp -R tests/dead-code-sweep/fixtures/node-app /tmp/node-app
cd /tmp/node-app && git init -q && git add -A && git commit -q -m "initial commit"
```

Leave `no-tests-script` as a plain folder.

Both test suites need nothing installed: `python3 -m unittest discover -s tests` and
`npm test`.
