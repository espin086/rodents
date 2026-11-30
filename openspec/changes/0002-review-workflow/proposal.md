# Shared agent harness and reviewable contribution workflow

## Why

JJ's foundation PR #1 review requests Codex discovery without duplicated Claude procedures,
a standard PR template, and smaller commits and PRs. Follow-up requirements add an informative
app home page and GitHub issue → merged planning PR → implementation sequence.

## What changes

This foundation review updates shared instructions, links existing skills for Codex, contribution
and PR/issue templates, a static home-page artifact and deployment/profile documentation.
The bootstrap PR predates the newly requested planning sequence; do not claim retroactive compliance.
Future application capabilities follow that sequence. The stronger API-backed merge gate is
specified separately below and is not implemented before this planning material is merged.

## Non-goals

No app database/API implementation, cloud deployment, automatic merge, private-site publication,
new commercial service promise, or claim that Claude hooks execute inside Codex.

## Follow-up gate implementation plan

Tracking issue: https://github.com/AI-Solutions-Lab-LLC/rodents/issues/3.
After this plan merges, implement the gate for that issue in a small PR.
Use trusted base policy and read-only GitHub API data. Validate issue identity, merged planning PR
into default branch, and merge ancestry; disallow application code in planning PRs, and require
separate planning review for semantic scope edits. Maintenance exemptions require a maintainer
label plus reason. Cover missing/incorrect/unmerged plans, fork PRs and tampered PR policy files.
The gate can prevent merges, not observe when a person first typed code locally.

## Sources

- Context lake draft ADRs 0017 (home page), 0018 (issue-first), 0019 (shared harness), in context PR #1.
- https://github.com/AI-Solutions-Lab-LLC/rodents/pull/1#pullrequestreview-5191568846
- Existing foundation change 0000; current path-only checker in `.github/scripts/check_pr_gates.py`.

## Context link update

Connection PR #2 was merged into this foundation during review. Preserve its nonrecursive
CI/review behavior and advance the private lake gitlink to `de42bd55f7b2268443fa4e46c13e74f99bdab144`,
which contains the revised hosting and contribution ADRs. The shared AGENTS entry retains
missing-access fallback; no private content enters builds or the static site.
