#!/usr/bin/env bash
# UserPromptSubmit: point at lake pages whose filename or first heading matches prompt words.
# Emits paths only (progressive disclosure). Silent when nothing matches.
set -u
root="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
[ -d "$root/context-lake" ] || exit 0
# An empty lake (only .gitkeep) is normal: stay silent.
[ -n "$(find "$root/context-lake" -name '*.md' -print -quit 2>/dev/null)" ] || exit 0
prompt="$(cat | python3 -c 'import json,sys; print(json.load(sys.stdin).get("prompt",""))' 2>/dev/null)"
[ -n "$prompt" ] || exit 0
words="$(printf '%s' "$prompt" | tr -cs 'A-Za-z0-9' '\n' | awk 'length($0)>=5' | tr 'A-Z' 'a-z' | sort -u | head -12)"
[ -n "$words" ] || exit 0
hits=""
while IFS= read -r w; do
  m="$(cd "$root" && grep -rli --include='*.md' -m1 -e "$w" context-lake 2>/dev/null | head -5)"
  [ -n "$m" ] && hits="$hits"$'\n'"$m"
done <<< "$words"
hits="$(printf '%s\n' "$hits" | grep -v '^$' | grep -v 'README.md$' | sort | uniq -c | sort -rn | head -6 | awk '{print $2}')"
[ -n "$hits" ] || exit 0
printf 'Context lake pages likely relevant (read only what you need):\n%s\n' "$hits"
exit 0
