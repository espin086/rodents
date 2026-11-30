#!/usr/bin/env bash
# Run only in disposable checkouts after workflow privacy/pin checks.
set -euo pipefail
source_dir=$(cd "$1" && pwd)
target_dir=$(cd "$2" && pwd)
repo=$3
case "$repo" in context-lake|rodents) ;; *) exit 2 ;; esac
sha=$(git -C "$source_dir" rev-parse HEAD)
cd "$target_dir"
[ -z "$(git status --porcelain)" ] || { echo 'Destination checkout is dirty'; exit 1; }
base=$(git symbolic-ref --short HEAD)
head=$(git rev-parse HEAD)
git fetch --no-tags "$source_dir" "$sha"
git config user.name 'mirror bot'
git config user.email 'mirror-bot[bot]@users.noreply.github.com'
# Materialize a source tree in a temporary index; include deterministic personal overlay.
index_dir=$(mktemp -d)
trap 'rm -f "$index_dir/index" "$index_dir/modules"; rmdir "$index_dir"' EXIT
snapshot_tree() {
  local revision=$1 blob
  GIT_INDEX_FILE="$index_dir/index" git read-tree "$revision"
  if [ "$repo" = rodents ]; then
    git show "$revision:.gitmodules" > "$index_dir/modules"
    test "$(git config -f "$index_dir/modules" --get submodule.context-lake.url)" = 'https://github.com/espin086/context-lake.git'
    git config -f "$index_dir/modules" submodule.context-lake.url 'https://github.com/espin086/context-lake.git'
    blob=$(git hash-object -w "$index_dir/modules")
    GIT_INDEX_FILE="$index_dir/index" git update-index --add --cacheinfo "100644,$blob,.gitmodules"
  fi
  blob=$(printf '%s\n' "$revision" | git hash-object -w --stdin)
  GIT_INDEX_FILE="$index_dir/index" git update-index --add --cacheinfo "100644,$blob,.mirror-source"
  GIT_INDEX_FILE="$index_dir/index" git write-tree
}
previous=$(git show "$head:.mirror-source" 2>/dev/null || true)
if [ -n "$previous" ]; then
  [[ "$previous" =~ ^[a-f0-9]{40}$ ]]
  git cat-file -e "$previous^{commit}"
  test "$(snapshot_tree "$previous")" = "$(git rev-parse "$head^{tree}")" || { echo 'Destination drift: send edits upstream first'; exit 1; }
  git merge-base --is-ancestor "$previous" "$sha" || { echo 'Refusing stale or unrelated source'; exit 1; }
  if [ "$previous" = "$sha" ]; then
    echo 'changed=false' >> "$GITHUB_OUTPUT"
    exit 0
  fi
else
  [ -z "$(git ls-tree "$head")" ] || { echo 'First sync requires an empty root commit; existing files are not overwritten'; exit 1; }
fi
tree=$(snapshot_tree "$sha")
branch="sync/mirror-$sha"
existing=$(git ls-remote --heads origin "refs/heads/$branch" | cut -f1)
if [ -n "$existing" ]; then
  git fetch origin "refs/heads/$branch"
  test "$(git rev-parse 'FETCH_HEAD^{tree}')" = "$tree" || { echo 'Existing sync branch differs; refusing overwrite'; exit 1; }
else
  # Second parent retains original source commits and permits repeat drift verification.
  commit=$(printf 'chore: reconcile %s\n' "$sha" | git commit-tree "$tree" -p "$head" -p "$sha")
  git push origin "$commit:refs/heads/$branch"
fi
# Keep original source commits reachable even if the personal PR is squash-merged.
tag="refs/tags/upstream/$sha"
existing_tag=$(git ls-remote origin "$tag" | cut -f1)
if [ -n "$existing_tag" ]; then
  test "$existing_tag" = "$sha"
else
  git push origin "$sha:$tag"
fi
{ echo 'changed=true'; echo "branch=$branch"; echo "base=$base"; } >> "$GITHUB_OUTPUT"
