---
change: 0005-one-template-every-surface
milestone: template v0.2.0
depends_on: [0000-template-foundation, 0002-review-workflow]
supersedes: [0001-connect-context-lake]
status: proposed
issue: https://github.com/espin086/rodents/issues/33
---

# 0005: One template, every surface

Planning-only. This change must merge before any of its tasks is implemented
(`CONTRIBUTING.md`). Refs #33. Closes the plan sub-issue #34. Schedules the open steps of #30.

## Outcome

A project made from this template has every surface on day one, and each is one command:

```
uv tool install <name>                 # or: uvx <name> --version
brew install <tap>/<name>              # macOS and Linux, from the project's tap
python -c "from <pkg> import greet"    # typed, importable Python API
<cli> hello JJ                         # CLI
<cli> serve --port 8000                # HTTP adapter (FastAPI), extra: api
<cli> mcp                              # MCP server over stdio, extra: mcp
docker run <image> serve --host 0.0.0.0
```

`context-lake/` is a plain, empty folder in every new project. It is not a submodule, so a
clone never fails for lack of access to a private repository.

There is one template, and it lives at `espin086/rodents`. The repository moved
there from the `AI-Solutions-Lab-LLC` organization on 2026-11-28. `espin086/template-python-cli`
was archived the same day; the repos that still sync from it are repointed in task A4.

## Why

The template ships a Typer CLI over a pure `core/` and one example command. Every project made
from it re-derives the same four things by hand: an importable API, an HTTP service, an MCP
server so agents can call the project, and an install path other than cloning. an earlier project,
`refinery` and `econometrics` each did part of this differently.

Three specific defects drive the change:

- **The lake is a private submodule.** `.gitmodules` points at
  a private `context-lake` repository. A contributor without access gets a failed
  `git clone --recurse-submodules`, and every project is tied to one lake. JJ's requirement
  (issue #33): the folder exists, holds no files, and is not a submodule.
- **Packaging is one standard behind.** `license = { file = "LICENSE" }` and the license
  classifier predate PEP 639. Dev dependencies sit in an extra, so they are published as
  package metadata; PEP 735 dependency groups keep them out. There is no lock file, so CI, the
  image and a laptop can resolve different versions.
- **Two templates.** On 2026-11-27, 44 shared files differed between this repo and
  `espin086/template-python-cli`, and three downstream repos sync from the personal copy
  (#30). Adding surfaces to one copy would widen the drift.

Context-lake pages relied on: none. The lake was not read for this plan, because this change
removes the template's dependency on it. Local evidence used: `AGENTS.md`, `CONTRIBUTING.md`,
`.claude/rules/layering.md`, `tests/architecture/test_layering.py`, `pyproject.toml`,
`Dockerfile`, `.templatesyncignore`, and changes 0000 to 0004 in this repo.

Prior changes relied on: `0000-template-foundation` (layering, release pipeline, harness
budget), `0001-connect-context-lake` (superseded here), `0002-review-workflow` (gates),
`0003-settings-and-doctor` and `0004-cloud-deployment` (both unimplemented; see "Order").

## What changes

- **Capability `python-api`**: the package root is the supported Python API. `__all__` lists
  it, every name is typed and documented, and a test fails when the list and the docs differ.
- **Capability `http-adapter`**: `src/<pkg>/rest/` holds a FastAPI app factory behind the
  `api` extra, with `/healthz`, `/version` and one route per public function. `<cli> serve`
  runs it. No authentication (non-goal).
- **Capability `mcp-adapter`**: `src/<pkg>/mcp_server/` holds an MCP server behind the `mcp`
  extra, built on the official `mcp` Python SDK, stdio transport. One tool per public
  function. `<cli> mcp` runs it. A tool handler validates, calls the public API and returns.
- **Adapter rules, enforced by tests**: `core/` imports no adapter; an adapter imports the
  public API and holds no logic; a parity test fails when a public function is missing from
  the CLI, HTTP or MCP adapter without a recorded exemption.
- **Capability `context-lake-folder`**: remove `.gitmodules` and the gitlink. Track
  `context-lake/.gitkeep` and nothing else. The lake rule, skill and hook read the folder when
  a project has filled it and say so when it is empty. A pre-commit hook refuses a gitlink at
  that path. `0001-connect-context-lake` is marked superseded.
- **Capability `distribution`**: PEP 639 license metadata, PEP 735 dependency groups, extras
  `api`, `mcp` and `all`, a committed `uv.lock`, `uv sync --locked` in `make install`, CI and
  the image. A CI job installs the built wheel with `uv tool install` and runs it. A Homebrew
  formula is generated from the release and proposed to a tap by the release workflow, behind
  the `BREW_TAP` repository variable.
- **Capability `template-unification`**: port what exists only in the personal copy (the
  pull-request-closes-an-issue hook, rule, Codex hook and CI gate), reconcile the files that
  differ, repoint downstream syncs, archive the personal copy.
- **Ownership move**: the repository's own names follow it to `espin086`. 31 files name the
  organization today (URLs in `pyproject.toml`, the image namespace, the README, docs, the
  site page). Organization secrets did not move with the repository and are re-added as
  repository secrets.
- **Harness and docs**: `AGENTS.md`, `layering.md`, `openspec/config.yaml` and `README.md`
  name the new adapters and the folder. `scripts/rename.py` renames every new name.

## Non-goals

- `init`, `doctor`, the settings registry and secrets (0003), and cloud deployment (0004).
  `serve` takes `--host` and `--port` as plain flags until 0003 declares them as settings.
- Authentication, CORS policy or rate limiting for the HTTP adapter. It binds to `127.0.0.1`
  by default.
- A remote (HTTP) transport, OAuth or a registry listing for the MCP server.
- Making this repository public (#32) and the PyPI name check (#31). Homebrew needs a public
  download, so the formula job stays off for a private project; #31 should land before any
  project's first public release.
- Rewriting `src/` in existing downstream repos. `.templatesyncignore` leaves `src/`,
  `tests/` and `pyproject.toml` to each project, so the sync delivers only harness, CI and
  workflow files. `docs/MIGRATING.md` describes the manual steps for the rest.
- Filling the lake. The template ships the folder empty.

## Order

0005 does not need 0003 or 0004. If 0003 lands first, `serve` and `mcp` declare their host,
port and transport as settings and the parity test gains a `doctor` exemption row. If 0005
lands first, 0003 picks those flags up. Either order is a one-task follow-up, recorded in
`tasks.md` (H4).

## Risks

- **Scope.** Six capabilities in one change. Mitigation: eight waves, each a reviewable unit
  with its own tests; wave A (unification) and wave B (lake folder) touch no application code
  and can merge first.
- **Optional extras that are not installed.** `<cli> serve` without the `api` extra would
  raise `ImportError`. Mitigation: the command catches it, prints the exact install line and
  exits 3 (config), and a test runs it in an environment without the extra.
- **Homebrew build time and failure modes.** A formula that builds `pydantic-core` from
  source needs Rust and minutes. Mitigation: see `design.md` D5; the formula is verified with
  `brew install` and `brew test` on a real Mac before the release job is enabled.
- **MCP SDK churn.** The SDK's server API has changed between releases. Mitigation: pin a
  minimum version read from its current documentation at implementation time, and keep the
  adapter to one small module so an upgrade is one file.
- **Downstream repos that have the submodule.** Removing it in the template does not remove
  it downstream (`context-lake` and `.gitmodules` are in `.templatesyncignore`). Mitigation:
  `docs/MIGRATING.md` gives the commands; the pre-commit hook reports a remaining gitlink
  with those commands as the fix.
- **Startup budget** (0000 `harness` spec: `CLAUDE.md` plus rules under 150 lines).
  Mitigation: the ported rule is path-scoped, `context-lake-first.md` gets shorter, and the
  budget after the change is measured in the implementation PR body.
- **Private sync source.** Downstream repos repointed at this private repo need a token for
  the sync action. Mitigation: task A4 names the secret and checks one sync run per repo.

## Rollback

Each wave is its own commit set. Reverting wave B restores the submodule from git history
(the gitlink pinned commit `1faab36`). Reverting waves D to G removes the adapters without
touching `core/`. Archiving a repository is reversible in its settings.
