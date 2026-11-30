#!/usr/bin/env bash
# Fail when the index holds a gitlink (mode 160000) at context-lake.
# `git add` records one when a repository is cloned into the folder.
set -euo pipefail

if git ls-files -s -- context-lake | grep -q '^160000 '; then
  cat >&2 <<'MSG'
context-lake/ must stay a plain folder: a repository cloned into it was staged as a submodule.
Fix, keeping the files on disk:
  git rm --cached context-lake
  echo "context-lake/*" >> .git/info/exclude   # optional: keep the clone out of git status
  git add context-lake/.gitkeep
See docs/MIGRATING.md.
MSG
  exit 1
fi
