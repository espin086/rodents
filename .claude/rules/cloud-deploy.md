---
paths: ["src/**", "deploy/**", "templates/**", ".github/**", "Dockerfile", "compose.yaml"]
---
# Cloud deployment: the CLI may deploy infrastructure, only securely

Contract in `openspec/changes/0004-cloud-deployment/` (specs `cloud-target`, `cloud-deploy`).
Planned: the tests and adapters named below land with change 0004; until then this rule guides, not enforces.

- **Never pinned.** Provider (`gcp` | `aws`), project or account, region and environment are
  settings with no default. No project id, account id, service-account address, bucket or
  registry host literal anywhere in the repo; `tests/architecture/test_cloud_target.py` fails.
- **Operator identity only.** Plan, apply, test, destroy run from a human's terminal with their
  `gcloud` ADC or `aws sso` session. No service-account JSON or long-lived key, ever. CI uses
  OIDC (WIF / IAM role) only to roll an already-scanned image by digest. CI never applies.
- **Terraform, pinned, remote locked state**, one state per env, plan file then apply that
  plan, drift check first, `doctor --cloud` preflight, confirm or `--yes`.
- **Secrets by reference.** Terraform makes containers and IAM bindings; values enter only via
  `<cli> secrets set <key>` on stdin. Nothing secret in argv, env, `.tfvars`, outputs, state, logs.
- **Least privilege, private ingress, digest-pinned images, `prevent_destroy` on data,**
  budget alerts at 50/80/100 %, labels `app`/`env`/`managed-by`. Public ingress is a reviewed
  change, never a flag default. `destroy` touches data only with `--include-data` + typed confirm.
- Vendor SDKs and `gcloud`/`aws`/`terraform` calls live in `cloud/adapters/<target>/` and
  `secrets/<target>.py` only, behind `CloudTarget` / `SecretsBackend` with conformance suites.
