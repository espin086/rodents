# From CLI to hosted product

The foundation ships a working Typer/Rich CLI, test/build workflows and the release workflow
for PyPI, DockerHub and GHCR. FastAPI, SQLite/Postgres, vectors and production tenancy are
planned profiles, not implemented adapters in this starter.

Record each adopted profile as an OpenSpec change. The public-facing defaults below and the
project OpenSpec are the starting point; no lake pages are needed.
Do not fetch private context automatically in CI, agent review or package builds.

| Capability | Local default | Initial hosted direction |
|---|---|---|
| Compute | Python CLI; optional FastAPI | Cloud Run service for HTTP, Jobs for finite CLI batches, min instances zero |
| Operational records | SQLite | Supabase Postgres through the same owned repository contracts |
| Objects | Files | GCS Standard, matched region |
| Analytics | DuckDB when needed | BigQuery with bytes caps when workload warrants it |
| Vectors | Optional sqlite-vec extension | Supabase pgvector; benchmark before selecting |
| Cache | SQLite TTL | No separate service initially; optional Upstash if shared caching is needed |
| Documents | SQLite JSON | Postgres JSONB; TinyDB/Firestore only for a dedicated NoSQL requirement |
| Presentation | Typer + Rich | Same application behavior through FastAPI |

Domain/application services depend on owned ports. Concrete drivers and configuration live
in adapters/composition. Verify each replacement with real-engine contract and migration tests;
changing a connection URL alone is not portability. Keep public core independent of optional
private hosted extensions and secrets. Qualify tenant isolation, restore, auth and
operational ownership before enterprise deployment.

## Workflow artifacts

Existing `.github/workflows/ci.yml` runs tests/builds. Existing `release.yml` calls those checks
and publishes only after version/setup gates; see RELEASING. `templates/github/cloud-run.yml`
and `mirror-personal.yml` are inactive activation examples copied from the reviewed context
package, with companion `templates/scripts/prepare-mirror.sh`. Do not maintain divergent copies:
upgrade them in a reviewed template PR. Third-party action tags in these
examples must be resolved to reviewed immutable SHAs before production activation.

Cloud Run requires an implemented, tested API image pinned by digest, WIF, runtime/deployment
accounts, Secret Manager, and the named variables. Its example starts an IAM-private service;
application authorization is still required. No cloud resources are created in this review.
The mirror workflow requires private personal counterparts, protected default branches and a
scoped GitHub App. It refuses destination drift and checks the exact source tag
before a template mirror PR. No destination main writes or auto-merges.

## Secrets by execution location

Local: OS credential manager; ignored `.env` only when needed, outside builds and Git.
GitHub Actions: selected-repo or production-environment secrets. Personal repos:
separate repo/environment setup; secrets do not cross owner boundaries. Cloud Run:
Secret Manager runtime references and short-lived OIDC deployment identity. PyPI: Trusted
Publisher binding. DockerHub: scoped publisher token. Mirrors: scoped App installation token.
No credential values are synchronized in templates, files, images or mirror state.

Full cost assumptions and setup matrix live in the private context review. Costs target low
traffic first; account allowances, idle database costs, cross-provider egress and backup needs
must be recalculated before quoting a hosted price.

## Cloud targets: Google Cloud default, AWS supported, never pinned (planned, change 0004)

The CLI resolves its target from its own settings and refuses to run without them. There is
no default project, account, region or environment anywhere in the template, and a test
fails on any such literal. The planned mapping, one port and one conformance suite per row:

| Concern | Google Cloud (`gcp`) | AWS (`aws`) | Local twin |
|---|---|---|---|
| HTTP service | Cloud Run service, IAM-authenticated ingress, min instances 0 | App Runner (private) or ECS Fargate behind an authenticated ALB | `serve --host 127.0.0.1` |
| Finite CLI batch | Cloud Run Job + Cloud Scheduler | ECS Fargate task + EventBridge Scheduler | `<cli> <command>` |
| Secrets | Secret Manager, values via `secrets set` on stdin | Secrets Manager, same command | `0600` config file |
| Images | Artifact Registry, digest-pinned | ECR, digest-pinned | local build |
| Objects | GCS | S3 | files |
| IaC state | GCS bucket, versioned, locked | S3 bucket, versioned, lockfile | refused |
| CI deploy identity | Workload Identity Federation | IAM OIDC role scoped to repo, branch, environment | n/a |
| Cost | Billing budget 50/80/100 %, bounded max instances | AWS Budgets 50/80/100 %, bounded task count | n/a |

The security contract (operator identity only, Terraform with remote locked state,
plan-then-apply, secrets by reference, least privilege, private ingress, `prevent_destroy` on
data, CI never applies) is normative in
[change 0004](../openspec/changes/0004-cloud-deployment/proposal.md) and summarized in
`.claude/rules/cloud-deploy.md`. `doctor --cloud` and `secrets check` list every required
secret by name, locally and in the vendor store, with the command that fixes it
([change 0003](../openspec/changes/0003-settings-and-doctor/proposal.md)). Nothing in this
section is implemented yet; the tables describe the accepted direction.
