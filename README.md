# agent-skills

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![validate](https://github.com/vibbs/agent-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/vibbs/agent-skills/actions/workflows/validate.yml)

**Beyond the code.** Most agent skills help you write code faster. These help with
everything around the code: setting a project up to a standard, explaining how it works,
and knowing when it's ready to ship.

A collection of reusable skills for AI coding agents. Each skill is a folder with a
`SKILL.md` and any supporting references, assets or scripts, written to the open
[Agent Skills specification](https://agentskills.io/specification) so it works in any
agent that supports the format, not just one. It is for developers who want to drop
well-tested, general-purpose workflows into Claude Code, Codex, Cursor, Copilot and
similar tools. This repository holds skills only; installation uses existing tools.

## Install

### Any agent: `skills` CLI

The [`skills` CLI](https://github.com/vercel-labs/skills) installs skills into the
agent directories it detects (Claude Code, Codex, Cursor, GitHub Copilot, Gemini CLI,
OpenCode, Windsurf and others).

```bash
npx skills add vibbs/agent-skills
```

Install a single skill:

```bash
npx skills add vibbs/agent-skills --skill architecture-explainer
```

Useful flags: `--list` shows the available skills without installing, `-a <agent>`
targets specific agents (for example `-a claude-code codex`), `-g` installs for your user
instead of the current project, and `-y` skips prompts.

### Claude Code: plugin marketplace

In Claude Code:

```
/plugin marketplace add vibbs/agent-skills
/plugin install vibbs-agent-skills@vibbs-agent-skills
```

Or from a shell:

```bash
claude plugin marketplace add vibbs/agent-skills
```

```bash
claude plugin install vibbs-agent-skills@vibbs-agent-skills
```

The plugin installs every skill in this repository. Plugin skills are namespaced, so
skills appear as `vibbs-agent-skills:<skill-name>`. Only `skills/` is copied into the
plugin cache.

Adding the marketplace clones the whole repository, including the preview media under
`docs/`. To check out only what the plugin needs, add it with a sparse checkout:

```bash
claude plugin marketplace add vibbs/agent-skills --sparse /.claude-plugin /skills
```

Keep the leading slashes. Without them, `skills` also matches `docs/skills/`, and the
preview media gets checked out anyway.

### Claude apps (web and desktop): upload a ZIP

Untested. In claude.ai and the Claude desktop app (outside the Code tab, which uses the
plugin instructions above), custom skills are installed by uploading a ZIP. Package the
skill folder itself, so the ZIP's root is the folder, not the repository:

```bash
cd skills/docs && zip -r ../../architecture-explainer.zip architecture-explainer
```

Then, in Claude, open Customize > Skills (Settings > Capabilities in some versions), click
"+", choose "Create skill", then "Upload a skill", and select the ZIP. Skills require code
execution to be enabled; on Free, Pro and Max plans that is under Settings > Capabilities.
Uploaded skills are private to your account. See
[Use Skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

Skills uploaded this way run in Claude's code execution sandbox, not on your machine, so
anything a skill installs or downloads depends on that sandbox's network access.

### Manual

Copy a skill folder from `skills/<bucket>/` into your agent's skills directory (for example
`.claude/skills/` or `.agents/skills/`). Per-agent manual instructions are untested.

## Skills

Skills are grouped into buckets under `skills/`: `operations/`, `mcp/` and `docs/`. The
plugin and `npx skills add` install every bucket; buckets only organise the repository,
so skill names and install commands don't change. Beta skills live in
`skills/in-progress/`, which the plugin leaves out; install those by name. Previews and
longer write-ups are in the [catalog](docs/catalog.md).

<!-- catalog:begin -->
### Operations

Skills for running and maintaining a project: knowing what it needs before it ships and as it grows, and keeping the codebase clean as it changes.

| Preview | Skill | Description | When it triggers |
|---|---|---|---|
| - | [`dead-code-sweep`](docs/skills/dead-code-sweep/) | Find and remove dead code in small, reviewable steps: unused imports, unreferenced private functions, unused exports inside an application, and whole unused files. | Use when the user asks to 'remove dead code', 'clean up unused code', 'find unused functions', 'delete unused imports', 'what code is never called?', 'prune this codebase', or wants a recurring cleanup pass over code that agents have been writing. |
| <a href="docs/skills/readiness-check/"><img src="docs/skills/readiness-check/media/preview.png" width="240" alt="readiness-check preview"></a> | [`readiness-check`](docs/skills/readiness-check/) | Review a project's production readiness by phase: work out whether it's in project setup, pre-launch, growth or scale, check what the current phase needs, and say what to skip for now. | Use when the user asks 'is this ready to launch?', 'what am I missing before going live?', 'production readiness check', 'review my app for production', 'what should I add next?', or is about to ship a vibe-coded or AI-built app to real users. |

### MCP

Skills for building Model Context Protocol servers and connectors.

| Preview | Skill | Description | When it triggers |
|---|---|---|---|
| <a href="docs/skills/fastmcp-server-scaffold/"><img src="docs/skills/fastmcp-server-scaffold/media/preview.png" width="240" alt="fastmcp-server-scaffold preview"></a> | [`fastmcp-server-scaffold`](docs/skills/fastmcp-server-scaffold/) | Scaffold a production-shaped Python MCP server on FastMCP that fronts an authenticated REST API on behalf of the signed-in user. | Use when the user wants to create, start or bootstrap an MCP server in Python or FastMCP, wrap an API as MCP tools, build an MCP connector for Claude, Cursor, VS Code or Codex, or set up a new MCP project with auth. |

### Docs

Skills for explaining a system to the people who need to understand it.

| Preview | Skill | Description | When it triggers |
|---|---|---|---|
| <a href="docs/skills/architecture-explainer/"><img src="docs/skills/architecture-explainer/media/preview.png" width="240" alt="architecture-explainer preview"></a> | [`architecture-explainer`](docs/skills/architecture-explainer/) | Build an interactive, self-contained HTML architecture explainer. | Use whenever the user wants to visualize or explain a system: "how does X work", "diagram our architecture", "system overview", "component map", "explain this pipeline", "make a diagram for the blog / for a client / for the docs", HLD or LLD, data flow, or turning a codebase or design doc into something a reader can explore. |
<!-- catalog:end -->

The `readiness-check` skill reviews projects against the
[BlockSimplified Vibecoder Production Roadmap](https://www.blocksimplified.com/blog/vibe-to-prod-what-your-project-needs-for-production),
which sorts a public list of 111 production topics into phases and levels.

## Compatibility

Tested so far:

- Installation with `npx skills add` from a local checkout, into a temporary project
  directory, for the `claude-code` and `codex` targets.
- The Claude Code plugin and marketplace manifests pass `claude plugin validate`, and
  `claude plugin marketplace add` / `claude plugin install` succeed from a local checkout
  (Claude Code 2.1.302).

Skill behaviour has not yet been tested end to end in any specific agent. This list is
updated as testing happens.

## Bundled scripts

Some skills ship scripts (for example, a build linter or a screenshot checker). Nothing
runs automatically on install; scripts run only when an agent or you invoke them, and
the agent normally asks before running commands. Each skill's `README.md` lists its
scripts and what they need. Read them before running them.

## Creating a new skill

1. Create `skills/<bucket>/<skill-name>/SKILL.md`. The folder name must equal the `name`
   field, and names are unique across buckets. Put a new skill in `in-progress/` until it
   has been tried end to end, then move it to a topic bucket. A new topic bucket needs a
   `README.md` and an entry in the plugin's `skills` list in
   `.claude-plugin/marketplace.json`.

   ```
   skills/<bucket>/<skill-name>/
   ├── SKILL.md        required: frontmatter (name, description) + instructions
   ├── README.md       short human-facing summary and example
   ├── references/     optional: docs the agent reads on demand
   ├── scripts/        optional: executable code
   └── assets/         optional: templates, data, static files
   ```

   Write the `description` as what the skill does followed by a "Use when ..." sentence.
   The catalog below is generated from it.

2. Validate it (requires [uv](https://docs.astral.sh/uv/)):

   ```bash
   scripts/validate.sh
   ```

3. Add its overview page and, optionally, preview media. These live outside the skill
   so installs stay lean:

   ```
   docs/skills/<skill-name>/
   ├── README.md       overview: the problem, how it solves it, when to use it, install
   └── media/          optional, each file 2 MB or less
       ├── preview.png thumbnail shown in the skills table
       └── tour.gif    full preview shown in the catalog
   ```

4. Regenerate the skills table and catalog, then check the docs:

   ```bash
   scripts/update-catalog.py
   ```

   ```bash
   scripts/check-docs.py
   ```

5. Open a pull request. CI runs the validator, checks the table and catalog are current,
   checks the docs and media, and validates the Claude Code manifests.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Skills must be general-purpose, follow the spec,
and pass validation; one skill per pull request.

## License

[MIT](LICENSE) © Vaibhav Doddihal
