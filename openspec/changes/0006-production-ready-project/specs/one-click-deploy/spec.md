# one-click-deploy: spec delta (0006)

## ADDED Requirements

### Requirement: Deploy buttons for Google Cloud and AWS

`README.md` and `QUICKSTART.md` SHALL carry a "Deploy to Google Cloud" button and a "Deploy
to AWS" button, each stating next to it what the click does.

#### Scenario: Buttons are present and honest
- **WHEN** `tests/test_readme.py` reads both files
- **THEN** each SHALL contain both buttons as linked images
- **AND** the text beside each SHALL say that it opens a guided session and that the reader
  confirms the plan before anything is created

#### Scenario: Buttons point at this project
- **WHEN** `scripts/rename.py` has run
- **THEN** each button URL SHALL carry the renamed repository and no template name

#### Scenario: Links resolve
- **WHEN** the link check runs in CI on a public repository
- **THEN** both button targets SHALL return a success status

### Requirement: A click creates nothing without confirmation

No resource SHALL be created by following a button until a human has seen what will be
created and confirmed it.

#### Scenario: Google Cloud
- **WHEN** the Google Cloud button is clicked
- **THEN** it SHALL open Cloud Shell with the repository cloned and `docs/deploy/gcp.md`
  shown as the walkthrough
- **AND** the first resource SHALL be created only when the reader runs the bootstrap command

#### Scenario: AWS
- **WHEN** the AWS button is clicked
- **THEN** it SHALL open the CloudFormation console with the bootstrap template pre-filled
- **AND** the stack SHALL be created only when the reader presses the console's create button

### Requirement: The buttons lead into the CLI's deploy commands

Each walkthrough SHALL end with the commands defined in change 0004, run by the signed-in
user, and SHALL NOT contain infrastructure commands of its own beyond bootstrap.

#### Scenario: Same commands on both clouds
- **WHEN** either walkthrough is followed to the end
- **THEN** the reader SHALL have run `<cli> deploy cloud plan`, read the plan,
  `<cli> deploy cloud apply` and `<cli> deploy cloud test`, in that order

#### Scenario: No raw cloud commands
- **WHEN** `tests/test_docs.py` scans the two walkthroughs
- **THEN** it SHALL find no `terraform apply`, `gcloud run deploy` or `aws` resource-creating
  command outside the bootstrap step

### Requirement: Bootstrap is minimal and secure

The bootstrap step SHALL create only what Terraform needs before it can run, and SHALL
follow the security rules of change 0004.

#### Scenario: AWS bootstrap stack contents
- **WHEN** `tests/test_bootstrap_template.py` parses the CloudFormation template
- **THEN** its resources SHALL be exactly a state bucket and a deploy role with its policy
- **AND** the bucket SHALL be encrypted, versioned and closed to public access
- **AND** the role SHALL carry a permissions boundary and SHALL NOT allow `*` on `*`

#### Scenario: No keys
- **WHEN** either walkthrough is scanned
- **THEN** it SHALL NOT instruct the reader to create, download or paste an access key or a
  service account key

#### Scenario: No default account
- **WHEN** the walkthrough reaches the first `deploy cloud` command without a configured
  project or account
- **THEN** the command SHALL exit 3 and name the `config set` fix, as 0004 requires

### Requirement: Infrastructure code is scanned, never applied, in CI

A pull request that touches `deploy/` SHALL be formatted, validated, linted and scanned for
misconfiguration, and CI SHALL NOT apply it.

#### Scenario: Scan
- **WHEN** a pull request changes a file under `deploy/`
- **THEN** CI SHALL run `terraform fmt -check`, `terraform validate`, `tflint` and a
  misconfiguration scan, and SHALL fail on a high-severity finding

#### Scenario: No apply in workflows
- **WHEN** `tests/architecture/test_deployment_files.py` scans `.github/workflows/`
- **THEN** it SHALL find no `terraform apply` and no `deploy cloud apply`

### Requirement: Each button was used once

Before the buttons are published, each SHALL have been followed to a verified deployment and
torn down.

#### Scenario: Recorded run
- **WHEN** wave C is marked complete
- **THEN** `tasks.md` SHALL hold, for each cloud, the date, the output of
  `<cli> deploy cloud test` and the output of `destroy`
