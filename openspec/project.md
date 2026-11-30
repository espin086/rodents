# rodents

## What this is

rodents: a mouse jiggler with a terminal UI. It moves the pointer and switches browser tabs
at random, human-looking intervals during working hours. The repository layout, gates and
release pipeline come from `espin086/project-template`, kept current by `template-sync.yml`.
Changes `0000` to `0007` under `openspec/changes/` are the template's own history; rodents
starts at `0008`.

## Where things live

| Thing | Path |
|---|---|
| Design decisions, rules, templates (shared across projects) | `context-lake/` (optional folder, empty in the template) |
| Specs and changes for this repo | `openspec/` |
| Agent harness (hooks, agents, skills, rules) | `AGENTS.md`, linked `.agents/` skills/rules, Claude-specific runtime in `.claude/` |
| Package | `src/rodents/` (`core/` pure; `engine.py` and `service.py` the jiggler; `data/` desktop drivers; `cli/`, `rest/`, `mcp_server/` and `tui/` adapters) |
| Gates | `.github/workflows/{ci,pr-gates,claude-review,codeql}.yml` |
| Release | `.github/workflows/release.yml`, `docs/RELEASING.md` |
| Settings, doctor, secrets (planned) | `src/<pkg>/{settings,config,doctor}.py`, `secrets/` — change 0003 |
| Cloud deployment, GCP or AWS (planned) | `src/<pkg>/cloud/`, `deploy/terraform/<target>/` — change 0004; rule `.claude/rules/cloud-deploy.md` |

## The one architectural rule

Logic in `core/` is pure and tested against known answers. Adapters hold no logic.
`tests/architecture/test_layering.py` enforces it.

Contribution sequence: GitHub issue → OpenSpec planning PR merged by maintainer → small
implementation PRs. See CONTRIBUTING.md. Current path-only gate limitations and the planned
stronger verification are recorded in change 0002.
