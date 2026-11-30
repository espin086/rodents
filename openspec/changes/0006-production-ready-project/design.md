# 0006: Design

## D1. Telemetry lives in adapters

```
src/<pkg>/
  telemetry.py        setup(), tracer(), meter(); the only module that imports opentelemetry
  cli/main.py         one span per command
  rest/app.py         FastAPI instrumentation, one span per request
  mcp_server/server.py   one span per tool call
  core/               no telemetry import, enforced by test
```

- `core/` stays pure. A function in `core/` that needs timing is wrapped by the adapter that
  calls it. `FORBIDDEN_IN_CORE` gains `opentelemetry` and `<pkg>.telemetry`.
- Packages, behind the `otel` extra: `opentelemetry-api`, `opentelemetry-sdk`,
  `opentelemetry-exporter-otlp`, `opentelemetry-instrumentation-fastapi`. Versions are pinned
  from their current release notes at implementation.
- Configuration is the standard `OTEL_*` environment variables
  (`OTEL_EXPORTER_OTLP_ENDPOINT`, `OTEL_SERVICE_NAME`, `OTEL_RESOURCE_ATTRIBUTES`,
  `OTEL_TRACES_SAMPLER`). They are declared in the settings registry of 0003, so `doctor`
  reports them and the architecture test for undeclared environment reads still passes.
- Off by default. `setup()` returns without importing the SDK when no endpoint is
  configured or the extra is missing. Nothing is exported to a default address.
- Span names are stable and low-cardinality: `cli.<command>`, `http.<method> <route>`,
  `mcp.<tool>`. Attributes come from an allowlist in `telemetry.py`. Inputs, outputs and
  secrets are not attributes.
- Logs carry `trace_id` and `span_id` when a span is active, so a log line leads to its
  trace.
- Metrics: a request or command counter and a duration histogram per surface. No business
  metrics; a project adds its own.
- Errors: an exception sets the span status and is recorded once, without the message when
  the exception type is on a redaction list.

Local stack: `compose.yaml` gains an `observability` profile with one `grafana/otel-lgtm`
container (collector, Tempo, Loki, Prometheus, Grafana). `docs/OBSERVABILITY.md` gives the
three commands that end with a trace on screen.

Cloud: the Terraform of 0004 gets an optional collector sidecar. On Google Cloud it exports
to Cloud Trace and Cloud Monitoring; on AWS it is the AWS Distro for OpenTelemetry collector
exporting to X-Ray and CloudWatch. The app speaks OTLP in both; only the collector differs.

## D2. What a deploy button can honestly do

Requirements pull in two directions: "one click" and "security best practices with
Terraform". 0004 already forbids applying from CI and requires a human to read a saved plan.
A button that creates resources with no review would break that rule.

**Decision:** the click opens an authenticated session and a walkthrough. The walkthrough
runs the CLI. The human confirms the plan.

| | Google Cloud | AWS |
|---|---|---|
| Button | Open in Cloud Shell | Launch Stack |
| What the click does | opens Cloud Shell, clones the repository, opens `docs/deploy/gcp.md` as a tutorial | opens the CloudFormation console with a bootstrap template pre-filled |
| What it creates before any confirmation | nothing | nothing; the console shows the stack for review |
| Bootstrap | `<cli> deploy cloud bootstrap` creates the state bucket and enables APIs, as the signed-in user | the stack creates the state bucket and a deploy role |
| Then | `<cli> deploy cloud plan`, read it, `apply`, `test` | open AWS CloudShell, run the same three commands |
| Identity | the user's own, no key file | the user's own, no key file |

- As far as this plan could establish, AWS CloudShell has no documented link that opens with
  a repository cloned, so the AWS button cannot mirror Google's. Task C3 re-checks this. The Launch Stack link is the AWS convention for "one click", and it needs a
  template at an S3 URL. That template is the only non-Terraform infrastructure in the
  project. It creates: an encrypted, versioned state bucket with public access blocked, and
  an IAM role limited by a permissions boundary. Terraform manages everything after it.
- The release workflow publishes the bootstrap template to a bucket named by the repository
  variable `AWS_BOOTSTRAP_BUCKET`. With the variable unset, the AWS button is omitted from
  the rendered README section and the docs explain the manual path.
- Both buttons need a public repository. Until wave E, they are documented and tested with
  the repository's private URL by a signed-in maintainer.
- `<cli> deploy cloud bootstrap` is the one command this change adds to 0004's set. It is
  added through a planning amendment to 0004, task C1, not built here.

Security rules the walkthroughs state and the Terraform enforces (all from 0004, repeated so
the docs are complete): no long-lived keys, workload identity for any automation, least
privilege roles, remote encrypted locked state, apply only a saved plan, secrets by reference
in the provider's secret manager, private ingress unless a flag says otherwise, pinned
provider versions with a committed lock file, a budget alert, and `destroy` behind a typed
confirmation.

CI adds: `terraform fmt -check`, `terraform validate`, `tflint` and a misconfiguration scan
(`trivy config`) on every pull request that touches `deploy/`. CI never plans against a real
account and never applies.

## D3. One formatter

Today `AGENTS.md` says Black then isort; pre-commit and CI run `ruff format` and Ruff's
import rule. Two tools that format the same file will sooner or later disagree.

| | Ruff only | Black and isort, Ruff lints |
|---|---|---|
| Tools to install and pin | 1 | 3 |
| Speed on a large repo | faster | slower |
| Matches the rule written in `AGENTS.md` and `refinery` | no, the rule changes | yes |
| Style | Black-compatible by design, line length 100 | Black |

**Decision: Ruff only** (`ruff format` plus `ruff check --select I --fix`), configured for
line length 100. `AGENTS.md`, `CONTRIBUTING.md`, the pull request checklist and
`.claude/rules` are changed to name it. This reverses a rule JJ wrote, so it is the first
thing to confirm in review. If the answer is no, the alternative is one line in the plan:
swap the hook and the CI step to Black and isort and remove `ruff-format`. Either way there
is one formatter.

## D4. Pre-commit set

Kept: large files, merge conflicts, TOML and YAML checks, private-key detection, end of file,
line endings, trailing whitespace, no commit to `main`, Ruff, actionlint, hadolint, gitleaks,
mypy.

Added: `no-lake-gitlink` (0005), `openspec validate` on changed change folders,
`terraform fmt` and `tflint` on `deploy/`, `shellcheck` on `scripts/` and `.claude/hooks/`,
`uv lock --check` when `pyproject.toml` changes, a Markdown link check for relative links,
and `check-jsonschema` for the workflow and issue-form files.

Slow hooks (mypy, tflint) run at `pre-push`, so a commit stays under a few seconds.
`make hooks` runs every stage; CI runs `pre-commit run --all-files` so local and CI agree.

## D5. Repository files

- **CODEOWNERS** by area: default owner, then `deploy/`, `.github/`, `src/*/telemetry.py`,
  `openspec/` listed separately so a project with more than one maintainer only edits lines.
- **Issue forms:** bug, change, hosting (existing), plus `plan` (the `Plan:` sub-issue the
  workflow requires) and `incident` (links to its runbook). `config.yml` disables blank issues
  and links the security policy.
- **Pull request template:** keeps its sections; gains an "Observability and deploy impact"
  line and the single formatter in its checklist.
- **Runbooks:** `docs/runbooks/README.md` (index and when to use each), `TEMPLATE.md`
  (symptom, impact, check, fix, verify, escalate), and `deploy.md`, `rollback.md`,
  `incident.md`, `rotate-secret.md`, `release.md`. Each names real commands from this
  template and is exercised once before it merges.
- **QUICKSTART.md:** five numbered stages (create from template, run locally, see a trace,
  deploy, verify and tear down), each ending with the command that proves the stage worked.
- **CHANGELOG.md:** unchanged in content. A test checks the Keep a Changelog headings and
  that `[Unreleased]` exists.

## D6. Badges and the coverage figure

A badge is a claim. Each one must be backed by something the repository produces:

| Badge | Backed by |
|---|---|
| CI | `ci.yml`, GitHub's own workflow badge |
| CodeQL | `codeql.yml`, GitHub's own workflow badge |
| Coverage | the percentage `ci.yml` measures on `main` |
| Release, Python versions, license | PyPI and GitHub metadata, once published |
| OpenSSF Scorecard | a `scorecard.yml` workflow, public repositories only |
| Docker image | the published image |
| pre-commit, Ruff, uv, OpenTelemetry, Terraform | static "built with" logos, grouped apart from the status badges and labeled as tooling |

Coverage: `ci.yml` on `main` writes the measured percentage to a JSON file on an orphan
`badges` branch, and the README reads it through a Shields endpoint badge. No third-party
account and no token. A hosted coverage service was rejected because it adds a secret and an
external dependency to every project made from the template. Limit: a Shields endpoint
cannot read a private repository, so the coverage badge renders only after publication; the
workflow badges work while private for signed-in viewers.

The banner is an SVG in `docs/assets/` with the project name and a one-line statement,
readable in light and dark themes. `scripts/rename.py` rewrites the banner text and every
badge URL.

`tests/test_readme.py` fails when a badge points at a workflow file that does not exist,
when a status badge is a static image with a hard-coded message such as "tests passing", or
when a badge URL still names the template after a rename.
