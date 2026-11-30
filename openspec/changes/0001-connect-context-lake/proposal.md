---
change: 0001-connect-context-lake
status: superseded
superseded_by: 0005-one-template-every-surface
---

# Connect the private context lake

## Outcome

An authorized maintainer can run `git submodule update --init -- context-lake`
and read the published CLI/FastAPI template review through a pinned submodule.

## Why

JJ requested connecting the AISL template to the private context-lake repo.
The foundation advertises a submodule but currently tracks neither its gitlink
nor `.gitmodules`. The lake review (a private lake page, not linked)
defines private access and standalone builds.

## What changes

- Add `context-lake/` with the confirmed private HTTPS remote and a fixed commit.
- Document initialization, review entry point, updates, and missing-access behavior.
- Keep automated review checkout independent of private-repo credentials.
- Preserve existing source/image exclusions and prove the package still builds.

## Non-goals

No new template framework, app code changes, credential provisioning, acceptance
of the draft ADRs, or merge of the existing template-foundation PR.

## Risks

| Risk | Mitigation |
|---|---|
| Private submodule breaks ordinary checkout/review | Explicit maintainer init; review jobs do not recurse |
| Referenced docs are on a review branch | Pin the published immutable commit and preserve branch reachability until merge |
| Existing template main is empty | Stack this change on the foundation branch; document merge ordering |

## Sources

- Submodule contract (a private lake page, not linked)
- [Template foundation](../0000-template-foundation/proposal.md)
