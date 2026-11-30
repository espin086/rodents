# cloud-deploy — spec delta (0004)

## ADDED Requirements

### Requirement: The CLI deploys infrastructure, securely

The CLI SHALL be the only path that creates, changes or destroys hosted resources, and it
SHALL do so only from a human operator's terminal with that human's identity, through
versioned Terraform with remote locked state, plan-then-apply, secrets by reference, least
privilege, private ingress, protected data and bounded cost.

#### Scenario: Operator identity only
- **WHEN** `deploy cloud plan|apply|test|destroy` runs
- **THEN** it SHALL authenticate with the operator's `gcloud` application-default credentials
  or `aws sso` session and print the principal
- **AND** it SHALL refuse (exit 3, naming the file or variable) when `GOOGLE_APPLICATION_CREDENTIALS`
  points at a service-account key file or `AWS_ACCESS_KEY_ID` is set, because a long-lived
  key is never the deploy identity

#### Scenario: CI never applies
- **WHEN** any workflow under `.github/` or `templates/github/` is scanned
- **THEN** none SHALL run `terraform apply`, `terraform destroy` or the CLI's `deploy cloud
  apply|destroy`; CI SHALL run only `terraform fmt -check` and `terraform validate` with no
  credentials, and the digest deploy workflow SHALL authenticate only through OIDC and only
  roll a revision of an already-applied service

#### Scenario: Remote locked state, one per environment
- **WHEN** `deploy cloud plan` runs
- **THEN** the backend SHALL be a versioned remote bucket with locking, keyed by
  `<app>/<env>`, and a local or unlocked backend SHALL be refused with the bootstrap fix

#### Scenario: Plan, then apply that plan
- **WHEN** `deploy cloud apply --env <e>` runs
- **THEN** it SHALL require a plan file saved for that env by `deploy cloud plan`, SHALL
  refuse a plan older than the current state serial, SHALL print the plan summary and SHALL
  require an interactive confirmation or `--yes`
- **AND** `plan -detailed-exitcode` SHALL be run first and a non-zero drift SHALL be shown

#### Scenario: Preflight
- **WHEN** any mutating `deploy cloud` command runs
- **THEN** it SHALL run `doctor --cloud` first and refuse on any failing check, printing the
  report and its fixes

#### Scenario: Secrets by reference
- **WHEN** Terraform runs
- **THEN** it SHALL create secret containers and IAM bindings only; no value SHALL appear in
  a variable, `.tfvars`, output, state, log or argv; credential-shaped variables SHALL be
  `sensitive = true` with no default
- **AND** values SHALL enter only through `<cli> secrets set <key>` (0003) on stdin

#### Scenario: Least privilege
- **WHEN** the module is applied
- **THEN** the service, the job and the scheduler invoker SHALL be distinct identities, each
  bound to only the secrets and buckets it consumes, and `doctor --cloud` `cloud:iam` SHALL
  fail naming any extra or missing binding

#### Scenario: Private by default, digest only
- **WHEN** a service is created
- **THEN** ingress SHALL require IAM authentication (`--no-allow-unauthenticated` / private
  App Runner or an authenticated ALB) and the image SHALL be referenced by digest
- **AND** opening public ingress SHALL require an explicit variable with no default and a
  reviewed change, never a CLI flag default

#### Scenario: Protected data
- **WHEN** `deploy cloud destroy --env <e>` runs
- **THEN** it SHALL remove compute, schedules, IAM and secret containers, and SHALL leave
  buckets, databases and backups (declared `prevent_destroy`) unless `--include-data` is
  given, a second typed confirmation matching the env name is entered and a verified export
  is on record

#### Scenario: Bounded cost
- **WHEN** the module is applied
- **THEN** a budget with 50/80/100 % alerts SHALL exist, services SHALL start at minimum
  instances zero with bounded maximum instances, concurrency and timeout, and every resource
  SHALL carry `app`, `env` and `managed-by=terraform` labels or tags
- **AND** the runbook SHALL state that alerts are not spend caps

### Requirement: Doctor checks the deployed instance

`doctor --cloud` SHALL check the target, identity, project or account, IaC binary and state,
drift, every required secret by name, IAM bindings, image digest, service health and budget,
each with a fix, printing no value.

#### Scenario: Every missing secret and its fix
- **WHEN** `doctor --cloud` runs with `secrets_backend=gcp` or `aws` and two required secrets
  absent from the vendor store
- **THEN** it SHALL list each as `missing → run: <cli> secrets set <key>`, report
  `cloud:identity`, `cloud:project`, `cloud:iac-binary`, `cloud:iac-state` and `cloud:iam`,
  and print no value
- **AND** a secret-valued key found in the local config file SHALL fail with the
  remove-and-re-enter fix

#### Scenario: Deployed service health is doctor's health
- **WHEN** `cloud:service` runs
- **THEN** it SHALL call the service URL from IaC outputs with the operator's identity token
  and SHALL pass only when the endpoint returns doctor's own `ok` summary
- **AND** an unauthenticated call SHALL be rejected by the platform; a `200` without a token
  SHALL fail `cloud:service` with the ingress fix

#### Scenario: Offline and bounded
- **WHEN** `doctor --offline --cloud` runs
- **THEN** every `cloud:*` and cloud `secret:*` check SHALL report `skip`
- **AND WHEN** a vendor call hangs
- **THEN** the check SHALL report `warn` after five seconds, never block the report

### Requirement: The remote instance is verified from the operator's terminal

`deploy cloud test --env <e>` SHALL prove the deployment without mutating it.

#### Scenario: Test journey
- **WHEN** `deploy cloud test --env <e>` runs after an apply
- **THEN** it SHALL check health, confirm an unauthenticated call is rejected, perform one
  bounded authenticated read, print each step's result and exit non-zero on any failure
- **AND** it SHALL submit no job, write no record and change no configuration

### Requirement: Container deployment is generated, not written

`deploy check|env|compose` SHALL generate the local container deployment from the resolved
configuration and diagnose it with doctor's checks.

#### Scenario: Secrets are referenced, never embedded
- **WHEN** `deploy compose` or `deploy env` runs
- **THEN** every secret SHALL appear as a variable name with no value, so the output is safe
  to commit

#### Scenario: Exposure is called out
- **WHEN** `deploy check` finds a non-loopback bind with no token
- **THEN** it SHALL report an error, not a warning, and exit 1
