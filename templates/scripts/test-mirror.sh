#!/usr/bin/env bash
# Local-only integration test; all push targets are temporary bare repositories.
set -euo pipefail
script=$(cd "$(dirname "$0")" && pwd)/prepare-mirror.sh
fixture=$(mktemp -d)
export GITHUB_OUTPUT="$fixture/output"
export GIT_AUTHOR_NAME='Mirror test' GIT_COMMITTER_NAME='Mirror test'
export GIT_AUTHOR_EMAIL='test@example.invalid' GIT_COMMITTER_EMAIL='test@example.invalid'
git init -q -b main "$fixture/source"
git init -q -b main "$fixture/target"
git init -q --bare "$fixture/remote.git"
source_repo="$fixture/source"
target_repo="$fixture/target"
git -C "$target_repo" remote add origin "$fixture/remote.git"
git -C "$target_repo" commit -q --allow-empty -m 'Empty baseline'
git -C "$target_repo" push -q origin main
run_snapshot() { : > "$GITHUB_OUTPUT"; bash "$script" "$source_repo" "$target_repo" "$1"; }
expect_failure() {
  if run_snapshot "$1" > "$fixture/failure.log" 2>&1; then
    echo 'Expected refusal but snapshot succeeded'; exit 1
  fi
}
merge_snapshot() {
  git -C "$target_repo" fetch -q origin
  git -C "$target_repo" merge --squash "origin/sync/mirror-$1" > /dev/null
  git -C "$target_repo" commit -q -m 'Reviewed snapshot'
  git -C "$target_repo" push -q origin main
}
printf 'first\n' > "$source_repo/data.md"
git -C "$source_repo" add .
git -C "$source_repo" commit -q -m 'First source'
first=$(git -C "$source_repo" rev-parse HEAD)
run_snapshot context-lake
run_snapshot context-lake # Reuse branch without forcing.
test "$(git -C "$fixture/remote.git" rev-parse "refs/tags/upstream/$first")" = "$first"
merge_snapshot "$first"
run_snapshot context-lake
grep -qx 'changed=false' "$GITHUB_OUTPUT"
git -C "$source_repo" rm -q data.md
printf 'second\n' > "$source_repo/next.md"
git -C "$source_repo" add .
git -C "$source_repo" commit -q -m 'Delete and replace'
second=$(git -C "$source_repo" rev-parse HEAD)
run_snapshot context-lake
merge_snapshot "$second"
test ! -e "$target_repo/data.md"
# Old source is rejected even though target still matches its managed snapshot.
git -C "$source_repo" checkout -q --detach "$first"
expect_failure context-lake
git -C "$source_repo" checkout -q main
printf 'destination-only edit\n' > "$target_repo/next.md"
git -C "$target_repo" add .
git -C "$target_repo" commit -q -m 'Local drift'
expect_failure context-lake
# First sync refuses existing untracked management state/nonempty target history.
git init -q -b main "$fixture/unmanaged"
target_repo="$fixture/unmanaged"
printf 'keep\n' > "$target_repo/README.md"
git -C "$target_repo" add .
git -C "$target_repo" commit -q -m 'Existing files'
expect_failure context-lake
# Verify a template's deterministic URL overlay and unmodified gitlink.
git init -q -b main "$fixture/template-source"
git init -q -b main "$fixture/template-target"
git init -q --bare "$fixture/template-remote.git"
source_repo="$fixture/template-source"
target_repo="$fixture/template-target"
git -C "$target_repo" remote add origin "$fixture/template-remote.git"
git -C "$target_repo" commit -q --allow-empty -m Empty
git -C "$target_repo" push -q origin main
git config -f "$source_repo/.gitmodules" submodule.context-lake.path context-lake
git config -f "$source_repo/.gitmodules" submodule.context-lake.url 'https://github.com/espin086/context-lake.git'
git -C "$source_repo" add .gitmodules
git -C "$source_repo" update-index --add --cacheinfo "160000,$first,context-lake"
git -C "$source_repo" commit -q -m Template
third=$(git -C "$source_repo" rev-parse HEAD)
run_snapshot rodents
git -C "$target_repo" fetch -q origin
ref="origin/sync/mirror-$third"
test "$(git -C "$target_repo" rev-parse "$ref:context-lake")" = "$first"
git -C "$target_repo" show "$ref:.gitmodules" > "$fixture/modules"
test "$(git config -f "$fixture/modules" --get submodule.context-lake.url)" = 'https://github.com/espin086/context-lake.git'
printf 'PASS: first sync, rerun, squash/no-op, tag, deletion, stale source, drift, unmanaged target, URL overlay and exact gitlink. Fixtures: %s\n' "$fixture"
