# Runbook: rotate-secret

**Last exercised:** not yet exercised

Scope today: tokens the repository's workflows use (`DOCKERHUB_TOKEN`, `ANTHROPIC_API_KEY`,
`BREW_TAP_TOKEN`) and environment variables a local or container run reads. Secrets for cloud
targets come with change 0004. No step here prints a secret value.

## Symptom

A token leaked, a person with access left, or a provider reports expiry.

## Impact

A leaked token lets someone else publish images or call paid APIs under the project's name.

## Check

```bash
gh secret list
git log --oneline -5
```

`gh secret list` shows which secrets exist and when each was updated, never the values.

## Fix

1. Revoke the old token at its provider (Docker Hub, Anthropic, GitHub) before anything else.
2. Create the new token with the narrowest scope that works.
3. Store it: `gh secret set DOCKERHUB_TOKEN` (the command prompts for the value, so it never lands in shell history).
4. For a container run, pass the new value with `docker compose run -e NAME app --version` from an exported variable, never in `compose.yaml`.

## Verify

```bash
gh secret list
```

The updated secret shows today's date. Then re-run the failed workflow once.

## Escalate

If a value reached git history, treat it as public: rotate first, then open an incident issue with
the commit hash (never the value). See [incident](incident.md).
