#!/usr/bin/env bash
# Validate each OpenSpec change folder that a commit touches. Arguments are changed file paths.
set -euo pipefail

slugs=$(printf '%s\n' "$@" | sed -n 's#^openspec/changes/\([^/]*\)/.*#\1#p' | grep -v '^archive$' | sort -u || true)
status=0
for slug in $slugs; do
  [ -d "openspec/changes/$slug" ] || continue
  openspec validate "$slug" --type change || status=1
done
exit "$status"
