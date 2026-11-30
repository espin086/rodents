#!/usr/bin/env bash
# SessionStart: inject the smallest useful orientation. Index only, never page bodies.
set -u
root="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
cd "$root" || exit 0
branch="$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo '?')"
active=""
if [ -d openspec/changes ]; then
  # shellcheck disable=SC2010  # names are change slugs, never odd filenames
  active="$(ls -1 openspec/changes 2>/dev/null | grep -v '^archive$' | tr '\n' ' ')"
fi
if [ -f context-lake/README.md ]; then
  lake_line="Context lake index: context-lake/README.md. Read it before a design decision; open only the pages a task needs."
elif [ -n "$(find context-lake -type f ! -name .gitkeep -print -quit 2>/dev/null)" ]; then
  lake_line="Context lake: files present but no README.md index."
else
  lake_line="Context lake: this project has no lake pages (context-lake/ is empty, which is normal). Use local docs and specs."
fi
cat <<MSG
[rodents harness] branch=${branch}. Active OpenSpec changes: ${active:-none}.
${lake_line}
Procedures are skills: /lake /propose /ship /review-pr /release. Hard rules: CLAUDE.md.
MSG
exit 0
