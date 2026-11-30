# 0005: Design

Decisions a reviewer can disagree with before any code exists. Each has the alternative that
was rejected and why.

## D1. Layout: one public API, three thin adapters

```
src/<pkg>/
  __init__.py        public Python API: re-exports, __all__, __version__
  __about__.py       version, single source
  py.typed
  core/              pure functions over plain data (unchanged rule)
  cli/main.py        Typer adapter                      always installed
  rest/app.py        FastAPI adapter, create_app()      extra: api
  mcp_server/server.py   MCP adapter, build_server()    extra: mcp
```

- The adapters are named `rest/` and `mcp_server/`, not `http/` and `mcp/`. A subpackage
  called `mcp` next to an installed top-level `mcp` distribution is legal with absolute
  imports and still misleads every reader and some tools. `http` is already in
  `FORBIDDEN_IN_CORE` as the standard-library module.
- The public API is the package root. A separate `api.py` facade was rejected: with a
  FastAPI adapter in the same package, "api" would mean two things.
- Adapters import from the package root, not from `core/` directly. That makes the root the
  one surface the parity test has to enumerate, and it proves the public API is sufficient
  to build a real client.

## D2. What "thin" means, as a test

`tests/architecture/test_adapters.py` parses each adapter module and fails when:

1. `core/` imports `<pkg>.cli`, `<pkg>.rest`, `<pkg>.mcp_server`, `fastapi`, `uvicorn` or `mcp`.
2. An adapter module does not import the package root.
3. An adapter function body has more than a fixed number of statements (start at 12) or
   contains a loop or arithmetic. The limit is a constant in the test, raised on purpose with
   a reason in the commit.
4. A name in `<pkg>.__all__` that is a callable is not reachable from all three adapters and
   is not listed in `ADAPTER_EXEMPTIONS` with a one-line reason.

Rule 3 is crude on purpose. A precise definition of "logic" does not exist; a statement count
that fails loudly is a prompt to move code into `core/`.

## D3. HTTP adapter

- `create_app() -> FastAPI` is a factory, so tests build an app without a server and without
  import-time side effects.
- Routes: `GET /healthz` returns `{"status": "ok"}`, `GET /version` returns the version,
  `POST /hello` is the example. Request and response bodies are Pydantic models defined in
  the adapter; `core/` keeps taking plain data.
- A `ValueError` from the public API becomes a 422 with the message. Anything else is a 500
  without a traceback in the body.
- `<cli> serve --host 127.0.0.1 --port 8000` runs uvicorn. The default host is loopback; the
  container passes `--host 0.0.0.0` explicitly in `compose.yaml`.
- When 0003 lands, `/healthz` runs doctor's checks ("health is doctor"). Until then it is a
  liveness probe only, and the docs say so.

## D4. MCP adapter

- Official `mcp` Python SDK, stdio transport, one tool per public callable, tool name equal
  to the function name, description taken from the docstring's first line, input schema from
  the type hints.
- `build_server()` returns the server object; `<cli> mcp` runs it over stdio. Nothing is
  printed to stdout except protocol messages, because stdout is the transport. Logs go to
  stderr.
- The SDK version floor is chosen at implementation after reading its current docs and
  changelog, and recorded in the commit message. This plan does not name a version on
  purpose.
- Remote transport and auth are non-goals. A project that needs them adds its own change.
- `docs/MCP.md` gives the client configuration for Claude Code and Codex using `uvx`:
  `{"command": "uvx", "args": ["--from", "<name>[mcp]", "<cli>", "mcp"]}`.

## D5. Homebrew formula

Homebrew installs from a public URL, so this applies to a project that publishes to PyPI.

Two ways to write the formula were compared:

| | A. `resource` blocks (homebrew-core style) | B. venv plus hash-pinned wheels |
|---|---|---|
| How | one `resource` per dependency sdist, `virtualenv_install_with_resources` | create a venv in `libexec`, `pip install --require-hashes -r` a requirements file exported from `uv.lock` |
| Build | compiles `pydantic-core` from source, needs Rust | installs wheels, seconds |
| Accepted in homebrew-core | yes | no |
| Reproducible | yes, by sdist hash | yes, by wheel hash |

**Decision: B, in the project's own tap.** The tap is ours, so homebrew-core's rule against
wheels does not apply, and install time matters more than eligibility for a core formula. A
project that later wants homebrew-core writes formula A as its own change.

This is the decision most worth challenging. B must be verified on a real Mac with
`brew install --formula`, `brew test` and `brew audit` before the release job is enabled
(task G3). If Homebrew's sandbox blocks the network during `pip install`, B fails and the
change falls back to A; the task records which happened.

- `scripts/brew_formula.py` renders `Formula/<name>.rb` from: the name, description,
  homepage and license in `pyproject.toml`; the sdist URL and sha256 from the release; and
  `uv export --locked --no-dev --no-emit-project --format requirements-txt` for the pinned
  wheels. It is a pure render function plus a thin `__main__`, tested against a known-answer
  fixture.
- The release workflow gains `publish-brew`, after `publish-pypi`, only when the repository
  variable `BREW_TAP` (for example `espin086/homebrew-tap`) is set. It opens a
  pull request on the tap with the rendered formula. It never pushes to the tap's default
  branch. It authenticates with the `BREW_TAP_TOKEN` secret, scoped to the tap repository.
- The tap repository is created by the maintainer. Creating it is outside this repository
  and is called out as a manual step.

## D6. Packaging

| Today | After | Why |
|---|---|---|
| `license = { file = "LICENSE" }`, license classifier | `license = "MIT"`, `license-files = ["LICENSE"]`, no license classifier | PEP 639 |
| `[project.optional-dependencies] dev` | `[dependency-groups] dev` | PEP 735: dev tools stay out of published metadata |
| no extras for adapters | `api`, `mcp`, `all` | adapters are optional |
| no lock | `uv.lock` committed | one resolution for CI, image and laptop |
| `uv pip install -e ".[dev]"` | `uv sync --locked --all-extras` | lock is authoritative |
| image: `pip install` the wheel | image: `uv sync --locked --no-dev --no-editable --all-extras` into a venv copied to the runtime stage | image matches the lock |
| `python -m build` | `uv build` | one tool; `twine check --strict` stays |

`hatchling` stays as the build backend with a version floor that supports PEP 639. The
version stays single-sourced from `__about__.py`.

`pip install <name>` keeps working for users: none of this changes the published wheel
except its license metadata. The lock file governs development, CI and the image only.

`make audit` switches from `pip freeze` to auditing the exported lock, so the audit covers
what the image installs.

## D7. The lake folder

- Git cannot track an empty directory. The folder is tracked through `context-lake/.gitkeep`,
  a zero-byte file, and nothing else. "No files" is read as "no content".
- `.templatesyncignore` keeps `context-lake` so a sync never touches a project's lake.
  `.gitmodules` leaves that list because the file no longer exists.
- The folder stays out of the wheel, the sdist and the image (`pyproject.toml` sdist
  excludes, `.dockerignore`), as today.
- A local pre-commit hook, `no-lake-gitlink`, fails when the index holds a mode `160000`
  entry at `context-lake`. That is what `git add` records when someone clones a lake
  repository into the folder. The failure message gives the fix.
- Harness wording changes from "read the lake first" to "read the lake when the project has
  one". An empty folder is a normal state, reported once at session start, not an error.
- A project decides how to fill it: copy pages in, or keep its own private lake repository
  elsewhere and point agents at it. The template takes no position.

## D8. Unification with the personal copy

Rule for the 44 files that differ: this repository's version wins unless the personal copy
has behavior this one lacks. The known cases, from the commit history of both:

- the pull-request-closes-an-issue gate (personal `check_pr_gates.py` gate 5, hook, rule,
  `.codex/hooks.json`, tests),
- "skip Claude review when no key is configured" in `claude-review.yml`,
- bot exemptions in `pr-gates.yml`.

Task A1 commits the full table (file, which side wins, reason) to this folder as
`unification.md` before anything is ported, so the review happens on the table.

The personal copy's open issue (Looping agent: ship the unattended issue-to-merged
automation to every downstream repo) was transferred here as #38 on 2026-11-28, and the
personal copy was archived the same day at the maintainer's request. Porting (A1 to A3)
reads the archived repository.

## D9. Ownership

The repository was transferred from `AI-Solutions-Lab-LLC` to `espin086` on 2026-11-28, with
its issues, pull requests and branch ruleset. GitHub redirects the old address. What did not
move: the organization's Actions secrets (`ANTHROPIC_API_KEY`, `DOCKERHUB_USERNAME`,
`DOCKERHUB_TOKEN`, `PYPI_PROD`, `PYPI_TEST`). Until they are re-added as repository secrets,
the Claude review workflow skips and a release cannot publish. Task A6 renames what the
repository says about itself and lists the secrets to re-add. Names inside merged change
folders (0000 to 0004) are history and stay as written.

`claude-rodents` and `template-ds-monorepo` were archived on 2026-11-28 with a
description that points here. Neither had downstream repos, open issues or pull requests.
