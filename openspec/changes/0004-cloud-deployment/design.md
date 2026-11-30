# 0004 — Design

## Two targets, one contract

| Concern | Port (our namespace) | `gcp` adapter | `aws` adapter | Local twin |
|---|---|---|---|---|
| Operator identity | `CloudTarget.whoami()` | `gcloud auth application-default print-access-token` / ADC | `aws sts get-caller-identity` (SSO profile) | none needed |
| Target identity | settings, no default | `gcp_project` + `cloud_region` | `aws_account_id` + `cloud_region` | n/a |
| Secrets | `SecretsBackend` (0003) | Secret Manager via `gcloud secrets versions add --data-file=-`; runtime via SDK in `[gcp]` extra | Secrets Manager via `aws secretsmanager put-secret-value --secret-string file:///dev/stdin`; runtime via `boto3` in `[aws]` extra | `0600` file |
| HTTP service | `CloudTarget.service_url()` | Cloud Run service, `--no-allow-unauthenticated`, `0.0.0.0:$PORT` | App Runner (private) or ECS Fargate service behind an ALB with auth | `serve --host 127.0.0.1` |
| Finite job | `CloudTarget.run_job()` | Cloud Run Job + Cloud Scheduler | ECS Fargate run-task + EventBridge Scheduler | `<cli> <command>` |
| Image | digest-pinned | Artifact Registry | ECR | local build |
| Objects | ObjectStore (lake ADR-0008) | GCS | S3 | files |
| IaC state | `deploy/terraform/<target>/backend.tf` | GCS bucket, versioning, native lock | S3 bucket, versioning, `use_lockfile = true` (or DynamoDB table) | refused |
| CI deploy identity | OIDC only | Workload Identity Federation | IAM OIDC provider + role with `sub` condition on repo/branch/env | n/a |
| Budget | `CloudTarget.budget()` | Billing budget 50/80/100 % | AWS Budgets 50/80/100 % | n/a |

The vendor CLI is the operator-side transport on purpose: it uses the human's session, keeps
the value on stdin, and needs no SDK in the default install. Vendor SDKs appear only in the
optional extras and only inside `cloud/adapters/<target>/`; `tests/architecture` fails on any
import elsewhere. Every vendor call goes through `subprocess` with an argv list, `shell=False`,
and never a secret in argv.

## Settings added (all `advanced`, all `secret=False` except where noted, none with a default)

| Key | Env (`<PREFIX>_`) | Choices | Affects |
|---|---|---|---|
| `cloud_target` | `CLOUD_TARGET` | `gcp`, `aws` | every `deploy cloud` and `doctor --cloud` |
| `gcp_project` | `GCP_PROJECT` | — | `gcp` target |
| `aws_account_id` | `AWS_ACCOUNT_ID` | — | `aws` target |
| `cloud_region` | `CLOUD_REGION` | — | both |
| `cloud_env` | `CLOUD_ENV` | — | one Terraform state per value; `--env` flag wins |
| `secrets_backend` | `SECRETS_BACKEND` | `file`, `gcp`, `aws` | `secrets *`, `doctor` |
| `iac_state_bucket` | `IAC_STATE_BUCKET` | — | `deploy cloud plan|apply` |

`AWS_PROFILE`, `AWS_REGION`, `GOOGLE_APPLICATION_CREDENTIALS`, `CLOUDSDK_CORE_PROJECT` are
**not** read: the tool resolves the target from its own settings and passes `--project` /
`--profile`-free explicit arguments so an operator's ambient vendor state cannot redirect a
deploy. (They may be declared `standard=True` later if a project needs pass-through.)

## `doctor --cloud` checks (category `cloud`)

| Name | ok | fail → fix |
|---|---|---|
| `cloud:target` | target, project/account, region, env resolved | `run: <cli> config set <key> <value>` |
| `cloud:identity` | operator authenticated; principal printed (email/ARN) | `run: gcloud auth application-default login` / `aws sso login --profile <p>` |
| `cloud:project` | project/account exists and is reachable with this identity | names the missing role |
| `cloud:iac-binary` | Terraform within pinned range | install command |
| `cloud:iac-state` | remote backend configured, bucket exists, versioning/lock on | bootstrap module command |
| `cloud:iac-drift` | `plan -detailed-exitcode` == 0 | `run: <cli> deploy cloud plan --env <e>` |
| `secret:<key>` | present in the vendor secret store (by name) | `run: <cli> secrets set <key>` |
| `cloud:iam` | each runtime identity bound only to its secrets/buckets | names the extra or missing binding |
| `cloud:image` | service references a digest and it exists in the registry | `run: <cli> deploy cloud apply` after a release |
| `cloud:service` | health endpoint returns doctor's own `ok` | service logs command |
| `cloud:budget` | budget with 50/80/100 % alerts exists | `run: <cli> deploy cloud apply` |

All `network=True`; `--offline` skips them; each is bounded at five seconds per vendor call.

## Command flow

```
deploy cloud apply --env poc
  ├─ resolve settings (exit 3 on any missing)           no vendor call yet
  ├─ doctor --cloud (fail → exit 1, print the report)   preflight
  ├─ require a saved plan file for this env, newer than the state serial
  ├─ print the plan summary; confirm (TTY) or require --yes (non-TTY)
  ├─ terraform apply <planfile>   (argv list, cwd deploy/terraform/<target>, env scrubbed)
  └─ print outputs the CLI will read (service URL, job names, secret names); nothing retyped
```

`destroy` follows the same path with the data exclusion and typed confirmation of the
proposal's rule 8. `test` never mutates: health, an unauthenticated call that must be
rejected, a bounded authenticated read, each step printed with its result.

## Rejected

- **Pulumi / CDK**: fine tools, but the lake seed and an earlier project already chose Terraform and the
  conformance suite is about behaviour, not the IaC language.
- **Console-created resources**: anything found created by hand is imported or destroyed
  before acceptance (an earlier project, change 0018).
- **Ambient vendor configuration**: reading `CLOUDSDK_CORE_PROJECT` or `AWS_PROFILE` would
  make "not pinned to a project" depend on the operator's shell.
- **`apply` from CI**: would need long-lived or broadly scoped credentials in the org; the
  reviewed digest deploy workflow is the only CI-side mutation and it only rolls a revision.
