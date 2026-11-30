# cloud-target — spec delta (0004)

## ADDED Requirements

### Requirement: The target is configuration with no default

The provider, project or account, region and environment SHALL be declared settings with
no default, and no module, template, test, workflow or document SHALL carry an identifier
belonging to any project or account.

#### Scenario: Missing target exits before any vendor call
- **WHEN** any `deploy cloud` command, `doctor --cloud` or a cloud secrets backend runs
  without `cloud_target`, the matching `gcp_project` / `aws_account_id`, `cloud_region` or
  an environment
- **THEN** it SHALL exit 3 naming the setting and the `<cli> config set <key> <value>` fix
- **AND** no `gcloud`, `aws` or `terraform` process SHALL have been started (asserted with a
  fake vendor CLI that records invocations)

#### Scenario: Nothing is pinned to an owner's project
- **WHEN** `tests/architecture/test_cloud_target.py` scans `src/`, `deploy/`, `templates/`,
  `tests/`, `docs/` and `.github/`
- **THEN** it SHALL fail on any GCP project-id shaped literal, 12-digit AWS account id,
  `*.iam.gserviceaccount.com` address, `arn:aws:iam::<account>` value, `gs://` or `s3://`
  bucket name, or registry host that is not a `vars.`/`${{ }}`/`var.` reference
- **AND** the template's own CI SHALL run that test

#### Scenario: Ambient vendor state is ignored
- **WHEN** `CLOUDSDK_CORE_PROJECT`, `GOOGLE_CLOUD_PROJECT`, `AWS_PROFILE`, `AWS_REGION` or
  `AWS_DEFAULT_REGION` are set in the operator's shell and the tool's own settings name a
  different project or region
- **THEN** every vendor invocation SHALL pass the tool's values explicitly and the ambient
  variables SHALL NOT be read (0003's undeclared-env test covers the read; a recorded
  invocation covers the argv)
- **AND** `GOOGLE_APPLICATION_CREDENTIALS` and `AWS_ACCESS_KEY_ID` SHALL be declared as
  `standard=True` settings that are read only to refuse a long-lived key (cloud-deploy
  "Operator identity only"), never to authenticate

### Requirement: Two providers, one port

Google Cloud (`gcp`) and AWS (`aws`) SHALL be supported through a `CloudTarget` protocol and
a `SecretsBackend` adapter each, and both SHALL pass the same conformance suites.

#### Scenario: Conformance
- **WHEN** an adapter is registered for a target
- **THEN** it SHALL pass `tests/cloud/test_conformance.py`: `whoami` reports a principal,
  secrets round-trip by name with the value on stdin only, `iac_backend` refuses local
  state, `service_url` and `health` come from IaC outputs, `budget` reports thresholds
- **AND** the `secrets` suite from 0003 SHALL pass for the target's backend

#### Scenario: Vendor code stays in adapters
- **WHEN** `google.*`, `boto3`, `botocore` or a `gcloud`/`aws`/`terraform` subprocess call
  appears outside `cloud/adapters/<target>/` or `secrets/<target>.py`
- **THEN** `tests/architecture/test_layering.py` SHALL fail naming the file
- **AND** the default install SHALL import neither SDK; they live in the `[gcp]` and `[aws]`
  extras

#### Scenario: Equivalent resources
- **WHEN** `deploy/terraform/gcp/` and `deploy/terraform/aws/` are compared
- **THEN** they SHALL declare the same variables (`app`, `env`, `region`, `image_digest`,
  `secret_names`) and the same outputs (`service_url`, `job_names`, `secret_names`,
  `state_bucket`), so the CLI reads outputs without a per-target branch
- **AND** the mapping SHALL be Cloud Run service ↔ App Runner or ECS Fargate service (private
  ingress), Cloud Run Job + Cloud Scheduler ↔ ECS Fargate task + EventBridge Scheduler,
  Secret Manager ↔ Secrets Manager, Artifact Registry ↔ ECR, GCS ↔ S3, WIF ↔ IAM OIDC role
