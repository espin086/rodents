---
change: 0006-production-ready-project
milestone: template v0.3.0
depends_on: [0003-settings-and-doctor, 0004-cloud-deployment, 0005-one-template-every-surface]
status: proposed
issue: https://github.com/espin086/rodents/issues/37
---

# 0006: A project that can be deployed, observed and trusted

Planning-only. This change must merge before any of its tasks is implemented
(`CONTRIBUTING.md`). Refs #37.

## Outcome

A project made from this template goes from clone to a deployed, traced application by
following one page, and its README shows evidence a stranger can check:

```
make install && make check                     # hooks, one formatter, tests, coverage
docker compose --profile observability up      # app + collector + Grafana, traces visible locally
<cli> serve                                    # every request is a span when OTLP is configured
[Deploy to Google Cloud]  [Deploy to AWS]      # buttons in README.md and QUICKSTART.md
<cli> deploy cloud plan --env poc              # the buttons end here: 0004's commands
<cli> deploy cloud apply --env poc
<cli> deploy cloud test --env poc
```

The README opens with a banner, the technology logos, and live badges for CI, coverage,
release, license, CodeQL and supply-chain checks.

## Why

JJ's requirement (issue #37): applications need OpenTelemetry tracing and observability; the
template needs good pre-commit hooks and Python formatting, CODEOWNERS, a runbook section,
issue and pull request templates, a sensible CI/CD process and a QUICKSTART so everything is
deployable; one-click deploy buttons for AWS and Google Cloud that use security best practices
and Terraform; the CLI manages deployment and infrastructure; a CHANGELOG; and a README with
coverage and CI badges and logos that signal the repository can be trusted.

What already exists, so this change does not rebuild it:

- **CHANGELOG.md** with a CI gate (0000). It stays; this change only adds the badge and a
  check that the format holds.
- **CODEOWNERS**, three issue forms, a pull request template, pre-commit and CI (0000, 0002).
  This change completes and tightens them.
- **CLI-managed deployment and infrastructure with Terraform** (0004, planned and unbuilt):
  `deploy cloud plan|apply|test|destroy`, no default project, remote locked state,
  plan-then-apply, secrets by reference, CI never applies. This change adds the buttons that
  lead into those commands and does not restate them.

What is missing:

- **No telemetry.** No adapter creates a span, so a deployed app that is slow or failing
  gives no signal.
- **Two formatters.** `AGENTS.md` requires Black and isort after every Python edit;
  pre-commit and CI run `ruff format`. They can disagree, and `CONTRIBUTING.md` already
  carries a sentence about resolving that.
- **No path from the docs to a deployment.** `docs/HOSTING-PROFILES.md` describes hosting;
  nothing starts it.
- **No runbooks and no QUICKSTART.**
- **A README without evidence.** No badge, no coverage figure, no visual identity.
- **Private.** A private repository cannot be pinned on a profile, and deploy buttons need
  a public one (#32).

Context-lake pages relied on: none; 0005 removes the lake dependency. Local evidence:
`.pre-commit-config.yaml`, `.github/workflows/ci.yml`, `.github/ISSUE_TEMPLATE/`,
`.github/CODEOWNERS`, `AGENTS.md`, `docs/`, and changes 0003 to 0005.

Prior art to lift: the local Grafana stack (`grafana/otel-lgtm` in one container) and the
telemetry contract used in `espin086/claude-harness`.

## What changes

- **Capability `observability`**: an `otel` extra. Spans, metrics and trace-correlated logs
  are created in the adapters (CLI command, HTTP request, MCP tool call), never in `core/`.
  Configuration is the standard `OTEL_*` environment variables. With no endpoint configured
  the telemetry is a no-op. A compose profile runs a collector and Grafana locally. The
  Terraform of 0004 gains the wiring to Cloud Trace and to AWS X-Ray through a collector.
- **Capability `one-click-deploy`**: a "Deploy to Google Cloud" and a "Deploy to AWS" button
  in `README.md` and `QUICKSTART.md`. Each opens an authenticated cloud session with a
  guided walkthrough that runs 0004's commands. A human still reads the plan and confirms
  the apply. See `design.md` D2 for what "one click" can and cannot mean.
- **Capability `repo-standards`**: one formatter standard; a fuller pre-commit set
  (Terraform, shell, spelling of secrets, OpenSpec, the lake guard); CODEOWNERS by area; a
  `docs/runbooks/` section with a template and four runbooks; complete issue forms and pull
  request template; `QUICKSTART.md`; CI/CD that publishes coverage and scans infrastructure
  code; a check that `CHANGELOG.md` keeps its format.
- **Capability `readme-trust-signals`**: a README with a banner, logos and badges that are
  each backed by a real workflow or published metadata, a coverage badge fed by CI, and a
  test that fails on a badge with a hard-coded claim.
- **Publication**: the checks of #32, then public visibility, the template flag and the
  profile pin. This is the last wave and needs the maintainer.

## Non-goals

- The deploy commands, the Terraform modules' core resources and `doctor` (0003, 0004).
- A hosted observability vendor, dashboards for business metrics, alert rules, on-call.
- Applying infrastructure from CI. 0004's rule stands: CI plans and scans, a human applies.
- A deploy button that creates resources with no human confirmation.
- Publishing any repository other than this one.

## Order

Waves A (standards) and D (README) need nothing else and can land first. Wave B
(observability) needs the adapters of 0005. Wave C (buttons) needs the commands of 0004,
which needs 0003. Suggested build order across changes: 0005, 0006 A and D, 0003, 0004,
0006 B and C, then publication.

## Risks

- **"One click" overpromises.** A button cannot safely create cloud resources with no
  review. Mitigation: the button's promise is written next to it ("opens a guided session;
  you confirm the plan"), and D2 records the limit.
- **AWS bootstrap is not Terraform.** The AWS button uses a small CloudFormation stack to
  create the Terraform state bucket and the deploy role, because Terraform cannot create its
  own remote state before it has one. Mitigation: the stack is under 100 lines, creates
  nothing billable beyond an empty bucket, and everything else is Terraform (D2).
- **Button URL formats change.** Mitigation: the exact URLs are taken from Google's and
  AWS's current documentation at implementation, and a link check runs in CI.
- **Telemetry leaks data.** Span attributes can carry inputs. Mitigation: an allowlist of
  attribute names, a redaction test with a sentinel secret, and no request or tool-argument
  bodies in spans by default.
- **Telemetry cost and startup time.** Mitigation: the extra is optional, the SDK is not
  imported unless an endpoint is configured, and a test measures `<cli> --version` import
  time with the extra installed.
- **Badge rot.** A badge that points at a deleted workflow shows "unknown" forever.
  Mitigation: the README test resolves every badge to a file or endpoint in the repository.
- **Formatter change touches every Python file.** Mitigation: one mechanical commit with
  no other change, listed in `.git-blame-ignore-revs`.
- **Going public exposes history.** Mitigation: wave E runs the #32 checklist and stops on
  any finding. JJ's standing instruction of 2026-11-28 is that a repository that ever held a
  key is not made public.

## Rollback

Each wave is its own commit set. The `otel` extra and the compose profile are additive. The
buttons are links; removing them changes no infrastructure. Visibility can be set back to
private, though anything cloned while public stays cloned.
