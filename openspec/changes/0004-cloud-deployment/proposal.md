---
change: 0004-cloud-deployment
milestone: template v0.2.0
depends_on: [0003-settings-and-doctor]
status: proposed
issue: https://github.com/AI-Solutions-Lab-LLC/rodents/issues/10
---

# 0004 — Project-agnostic cloud deployment (Google Cloud and AWS), securely

Planning-only. This change must merge before any of its tasks is implemented
(`CONTRIBUTING.md`). Refs #10.

## Outcome

The CLI can stand up, check, test and tear down its own hosted deployment on **Google Cloud**
(default) or **AWS**, against whatever project or account the operator configures, and never
against one the template author owns:

```
<cli> config set cloud_target gcp          # or aws; no default
<cli> config set gcp_project <id>          # or aws_account_id; no default, ever
<cli> config set cloud_region us-central1  # no default
<cli> config set secrets_backend gcp       # file | gcp | aws
<cli> secrets check                        # every required secret, by name, in Secret Manager / Secrets Manager
<cli> doctor --cloud                       # identity, project, region, IaC binary, state backend, secrets, IAM, service health
<cli> deploy cloud plan  --env poc         # saved plan file, drift check, printed diff
<cli> deploy cloud apply --env poc         # applies THAT plan; refuses a stale one; preflights with doctor --cloud
<cli> deploy cloud test  --env poc         # health, auth rejection, bounded read journey, from the operator's terminal
<cli> deploy cloud destroy --env poc       # compute + IAM + secret containers; data only with --include-data + typed confirmation
```

Every command refuses to run without a configured target, project/account, region and
environment (exit 3, naming the `config set` fix) before it touches `gcloud`, `aws` or
Terraform. Every hosted resource is declared in Terraform under `deploy/terraform/<target>/`
and applied only from a human's terminal with that human's identity; CI never applies.

## Why

JJ's requirement (issue #10): support AWS as well as Google Cloud, make sure the CLI is not
pinned to any project he owns, and make it a rule that the CLI may deploy infrastructure but
must do so securely. an earlier project's change 0018 (`hosting.md`,
`credentials-and-integration.md`, scenarios OH14–OH17) already wrote that contract for GCP:
project with no default, Secret Manager only in cloud mode, `doctor --cloud` listing missing
secrets by name, Terraform with remote locked state and plan-then-apply, no downloaded keys,
CI never applies. An audit there found a real project id had leaked into prose as
if it were a default; the fix was "no module, template or test carries a project identifier".
This change lifts that contract into the template and adds an AWS twin so the same
declarations, checks and commands work on either provider.

Context-lake pages relied on:

- `context-lake/docs/proposals/python-cli-template/decisions/0007-google-cloud-compute.md`
  — Cloud Run services for HTTP, Cloud Run Jobs for finite CLI batches, min instances zero,
  bounded max instances/concurrency/timeouts, `0.0.0.0:$PORT`, ephemeral container files.
- `context-lake/docs/proposals/python-cli-template/decisions/0016-delivery-governance.md`
  — OIDC/WIF for GCP, never run untrusted PR code with publishing credentials.
- `context-lake/docs/proposals/python-cli-template/hosting-and-automation.md` — secrets by
  execution location; "Deploying the optional API profile"; budget alerts are advisory.
- `context-lake/openspec/project.md` — seeds **ADR-C-001** (Google Cloud; AWS when a client
  requires it), **ADR-C-011** (Terraform, GCS state, applied only through `<tool> infra
  plan|apply`), **ADR-C-012** (Secret Manager via ADC, WIF over service-account keys),
  **ADR-C-021** (cost guardrails). AWS was not in the lake; the divergence is recorded in
  `context-lake/context/30-adr/cloud/ADR-C-001-cloud-target.md` (lake change 0010) rather
  than silently picked (lake `CLAUDE.md`: "Where the lake and an earlier project disagree, log it"), with
  `ADR-C-011-infrastructure-as-code.md` and `ADR-C-012-secrets-in-cloud-mode.md` beside it.
- `templates/github/cloud-run.yml` (0002) — the manual deploy example this change
  parametrizes (region and registry host become variables).

## What changes

- **Capability `cloud-target`**: settings `cloud_target` (`gcp|aws`), `gcp_project`,
  `aws_account_id`, `cloud_region`, `cloud_env`, `secrets_backend` (`file|gcp|aws`), all
  `advanced`, all **without defaults**; a `CloudTarget` protocol with `gcp` and `aws`
  adapters (operator identity, secrets, IaC backend, service URL, health) and one conformance
  suite; an architecture test that fails on any project id, account id, service-account
  address, bucket or registry host literal anywhere in `src/`, `deploy/`, `templates/`,
  `tests/`, `docs/` or `.github/`.
- **Capability `cloud-deploy`**: the secure infrastructure contract (below), `doctor --cloud`
  checks registered in the `cloud` category, `secrets` `gcp`/`aws` backends through the
  vendor CLIs (`gcloud secrets versions add --data-file=-`, `aws secretsmanager put-secret-value
  --secret-string file:///dev/stdin`) so values stay in memory; `deploy cloud
  plan|apply|test|destroy`; `deploy check|env|compose` for the container path (an earlier project, change 0005);
  Terraform root modules `deploy/terraform/gcp/` and `deploy/terraform/aws/` with the same
  variables and outputs; CI runs `terraform fmt -check` and `validate` with no credentials.
- **Harness**: `.claude/rules/cloud-deploy.md` (this PR) stating the rule; `AGENTS.md`
  hard-rules line; review checklist rows; `settings.json` denies `terraform apply`,
  `terraform destroy`, `gcloud run deploy`, `aws … deploy` from agent Bash (the CLI runs
  them, a human runs the CLI).
- **Docs**: `docs/HOSTING-PROFILES.md` gains the AWS column and the target model (this PR);
  `docs/CLOUD-DEPLOYMENT.md` runbook lands with the implementation.

### The secure infrastructure rule (normative; mirrored in `.claude/rules/cloud-deploy.md`)

1. **Operator identity only.** Plan, apply, test and destroy run from a human's terminal with
   that human's `gcloud` ADC or `aws sso` session. No service-account JSON, no long-lived
   access key in a file, an env var, a `.tfvars` or an image. CI authenticates only through
   GitHub OIDC (WIF / IAM OIDC role) and only to deploy an already-built, already-scanned
   image by digest; CI never runs `apply`.
2. **No default project, account, region or environment.** Ever. Missing → exit 3 with the
   `config set` fix before any vendor call.
3. **Infrastructure as code, versioned, locked.** Every hosted resource is a Terraform
   resource; pinned Terraform and provider versions with the lock file committed; remote
   state with locking (GCS bucket with versioning / S3 bucket with lockfile or DynamoDB
   table), one state per environment; the CLI refuses local state.
4. **Plan, then apply that plan.** `plan -out` to a file, review, `apply <planfile>`; an
   apply without a saved plan or with a plan older than the current state serial is
   rejected; `plan -detailed-exitcode` is the drift check before every apply.
5. **Secrets by reference.** Terraform creates secret *containers* and IAM bindings; values
   enter only through `<cli> secrets set` (no-echo prompt → vendor CLI on stdin). Variables
   that could carry credentials are `sensitive = true`; no value in state, outputs, logs,
   args or Terraform variables. `doctor --cloud` lists required secrets by name.
6. **Least privilege, separate identities.** Distinct runtime identities for the service,
   the job and the scheduler invoker, each bound only to the secrets and buckets it uses;
   the deployer role is scoped; secret access is per-secret, not project-wide.
7. **Private by default.** Services start with IAM-authenticated ingress (`--no-allow-
   unauthenticated` / private App Runner or ALB with auth); opening public ingress is a
   separate reviewed decision, never a flag default. Images referenced by digest, never a
   floating tag.
8. **Protected data.** Buckets, databases and backup stores carry `prevent_destroy`;
   `destroy` removes compute, schedules, IAM and secret containers by default and data only
   with `--include-data`, a second typed confirmation and a verified export on record.
9. **Bounded cost.** Budget alerts at 50/80/100 %, min instances zero, max instances and
   concurrency bounded, every resource labelled/tagged `app`, `env`, `managed-by=terraform`.
   Alerts are not caps; the runbook says so.
10. **Preflight and proof.** Every mutating command runs `doctor --cloud` first and refuses
    on a failure; `deploy cloud test` verifies the deployed instance from the operator's
    machine before the change is called done.

## Non-goals

- Creating any cloud resource from this planning PR or from CI.
- Azure, Kubernetes (GKE/EKS), a service mesh, or multi-region.
- A FastAPI service to deploy; the Cloud Run / App Runner service target assumes a project
  adds one (an earlier project, change 0004). Until then the Jobs / ECS-task target deploys the CLI as a batch.
- Choosing the hosted database. The lake's ADR-C-004 (Supabase) and an earlier project, change 0018 (Firestore)
  differ; a project decides in its own change. This change only carries the secrets and
  compute contract both need.
- Secret rotation automation (a later change; the runbook records the manual path).

## Risks

- AWS has no proven reference in JJ's repos; the AWS adapter is modelled on the GCP one and
  the mapping is a judgment (App Runner ↔ Cloud Run service; ECS Fargate task / EventBridge
  Scheduler ↔ Cloud Run Job / Cloud Scheduler; Secrets Manager ↔ Secret Manager; ECR ↔
  Artifact Registry; S3 ↔ GCS; IAM OIDC role ↔ WIF). Mitigation: the conformance suite and
  `deploy cloud test` prove each adapter against a real, bounded smoke environment before
  the target is called supported; the lake ADR draft records the trigger to revisit.
- A leaked identifier. Mitigation: the literal scan in `tests/architecture/test_cloud_target.py`
  plus `gitleaks`; the PR body's checklist item "no project or account id anywhere".
- Vendor CLI drift (`gcloud`, `aws`, `terraform` flags). Mitigation: `doctor --cloud` pins
  and reports each binary's version range with the install command as the fix.
- The `hello` example and `cloud-run.yml` overlap. Mitigation: `cloud-run.yml` becomes the
  CI-side digest deploy; the CLI owns everything else.
