# Looks dead but isn't

The ways code is reached without its name appearing where a search or a tool would see
it. Check every candidate against this list. One match means **keep**, and the report
says which.

If you can see that a mechanism below exists in the repo but can't tell whether it
reaches this candidate, the verdict is **needs a person**, not remove.

## 1. Names built at run time

| Look for | Example |
|---|---|
| Attribute lookup by string | `getattr(obj, f"handle_{event}")`, `obj[name]()`, `globals()[name]`, `send(:"on_#{x}")` |
| Dynamic import | `importlib.import_module(path)`, `__import__`, `import(\`./themes/${name}.js\`)`, `require(variable)` |
| Reflection | Java or Kotlin `Class.forName`, C# `Activator.CreateInstance`, Go `reflect.ValueOf(x).MethodByName` |
| String-keyed registries | a dict or map from strings to functions built by scanning a module or folder |

How to check: find where the string is built. If it has a fixed prefix or suffix
(`handle_`, `on_`, `cmd_`, `test_`, `./themes/`), every name or file matching that
pattern is reachable. Keep them all.

## 2. Names that live in non-code files

A symbol referenced only from one of these is in use:

- config: YAML, TOML, JSON, INI, `.env` (`handler: app.tasks:send_digest`,
  `"entry": "src/worker.js"`)
- dependency-injection and plugin wiring: Spring XML, `entry_points`, `plugins:` lists,
  `INSTALLED_APPS`, `MIDDLEWARE`
- templates: Jinja, ERB, Handlebars, Vue or Svelte markup calling a helper or component
- infrastructure and CI: `Dockerfile`, `Procfile`, compose files, serverless or
  function manifests, workflow files, `Makefile`, cron definitions
- SQL, GraphQL schemas and resolvers matched by name
- docs that show a command or an import the user is told to run

The whole-word search in step 4 covers these as long as it runs over every tracked
file, not just source files. Check that it did.

## 3. Registration by decorator, annotation or side effect

The decorated thing is never called by name; the framework calls it.

- routes and handlers: `@app.route`, `@router.get`, `@app.task`, `@receiver`,
  `@pytest.fixture`, `@click.command`, `@Controller`, `@EventListener`,
  `#[tokio::main]`, `#[test]`
- registries: `@register`, `@plugin`, `@admin.register`, anything that adds the function
  to a list or dict when the module is imported
- an import made only for its side effect (`import app.signals`, `import './polyfills'`,
  `import _ "github.com/lib/pq"`)

Any decorator or annotation you don't recognise: assume it registers. Keep.

## 4. Found by location or file name

Frameworks load these because of where they are, not because anything imports them.

| Framework | Convention |
|---|---|
| Next.js, Nuxt, SvelteKit, Remix, Astro | files under `pages/`, `app/`, `routes/`, `src/routes/`; `middleware.*`, `layout.*`, `+page.*`, `+server.*`, `error.*`, `loading.*`; named exports such as `GET`, `POST`, `getServerSideProps`, `generateMetadata`, `loader`, `action` |
| Django | `models.py`, `admin.py`, `apps.py`, `signals.py`, `urls.py`, `management/commands/*.py`, `templatetags/*.py`, `migrations/` |
| Rails | anything under `app/`, `config/initializers/`, `lib/tasks/`; helper and callback method names |
| pytest, unittest, Jest, Vitest, Go test | `test_*.py`, `*_test.py`, `conftest.py`, `*.test.*`, `*.spec.*`, `*_test.go`, `__mocks__/`, `setupTests.*` |
| Serverless and edge | handler files named in a manifest; `api/` folders on Vercel and Netlify |
| Tooling | `*.config.*`, `.eslintrc.*`, `gulpfile.*`, `Rakefile`, `manage.py`, `noxfile.py`, `tasks.py`, `build.rs` |

If the repo has its own loader that scans a folder (search for `readdir`, `glob`,
`os.listdir`, `pkgutil.iter_modules`, `import.meta.glob`), every file in that folder is
reachable.

## 5. Public API

Used by code that isn't in this repository.

- a published library's exports: `exports` and `main` in `package.json`, `__all__`, names
  imported into a package's `__init__.py`, `pub` items of a library crate, exported Go
  identifiers in an importable package
- CLI commands, HTTP routes, RPC methods, webhook handlers, message consumers
- anything in a public SDK, a plugin interface, or a base class meant to be subclassed
- public names kept for backwards compatibility, usually next to a deprecation note

How to tell an application from a library: an application is run, a library is
imported. Signs of a library: it is published (a `name` and `version` with no
`"private": true`, a `[project]` table with a build backend, a crate with `[lib]`), or
other repositories depend on it. In a monorepo, a package other packages import is a
library to them: search the whole monorepo, not just the package.

Inside a library, what counts as private follows the language: a leading underscore in
Python (`_helper`, `_compat.py`), unexported names in JavaScript and TypeScript modules
that the exports map doesn't expose, lower-case identifiers and `internal/` packages in
Go, anything not `pub` in Rust. Private parts of a library can be candidates. Everything
else in it is public, even when nothing in the repo uses it and even when only the tests
do.

When you can't tell, treat it as a library.

## 6. Used only in some builds

- behind a feature flag, a build tag or conditional compilation (`#[cfg]`, `// +build`,
  `#ifdef`, `process.env.X` branches, `if TYPE_CHECKING`)
- platform-specific files (`*_windows.go`, `*.ios.tsx`, `*.android.tsx`)
- debug, profiling and REPL helpers a developer calls by hand
- code used only by scripts in `scripts/`, `tools/` or `bin/`, or by a notebook

A flag that is switched off is not proof the code is dead. That is a job for a
flag-cleanup pass with the flag's real state, not this skill.

## 7. Serialised, mapped or overridden

- ORM model fields, dataclass and struct fields, enum members: read by the database
  layer or a serialiser, not by name in code
- methods that override or implement something: `__repr__`, `__eq__`, `toString`,
  `equals`, lifecycle hooks (`componentDidMount`, `ngOnInit`, `setUp`), interface and
  trait methods, visitor methods (`visit_*`)
- fields read from templates or sent to a client as JSON

Fields and overrides are not candidates in this skill. Leave them.

## 8. Marked to keep

Any of these on or just above the candidate:

- a comment saying to keep it, or why it exists though unused. A comment or docstring
  that only describes what the code does, or what it was once for, is not a marker.
- `# noqa`, `// eslint-disable`, `// nolint`, `#[allow(dead_code)]`, `@SuppressWarnings("unused")`
- `@public`, `@api`, `@internal` used by a docs or API-extraction tool
- an entry in the dead-code tool's ignore list or a project allowlist

## 9. Generated and vendored

A header such as "Generated by", "DO NOT EDIT", "@generated", or a path such as
`generated/`, `gen/`, `*_pb2.py`, `*.pb.go`, `*.g.dart`, `vendor/`, `third_party/`.
Changes there are overwritten on the next generation or update. Never a candidate.

## Tests-only references

In an application, a function whose only references are in tests is not reached by the
product, but removing it means removing or breaking tests, and tests are the judge here.
Verdict: **needs a person**. List the function and the tests together. This includes
helpers that exist for the tests, such as a reset or seed function called from a setup
hook: say that is what it looks like, and leave it.

In a library this rule doesn't apply to public names. They are public API (section 5)
and are not candidates at all.
