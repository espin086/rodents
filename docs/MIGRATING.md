# Migrating a project off the context-lake submodule

Why this page exists: older projects made from this template carry `context-lake/` as a Git
submodule that points at a private repository. Anyone without access to that repository got a
failed clone step or a half-initialized folder. The template now ships `context-lake/` as a
plain, empty folder. A project that still has the submodule can drop it in one commit and keep
its files.

## Before you start

- Work on a branch, never on `main`.
- Decide what you want from the lake files. They stay on disk after the steps below. Copy the
  pages you want to keep into `docs/` or leave them in the folder as ordinary files.

## Steps

Run these from the project root.

1. Save the lake files, if the submodule was initialized:

   ```bash
   cp -R context-lake /tmp/context-lake-backup
   ```

2. Remove the submodule entry from Git and its configuration:

   ```bash
   git submodule deinit -f -- context-lake
   git rm -f context-lake
   rm -rf .git/modules/context-lake
   ```

3. Recreate the folder with the one tracked file:

   ```bash
   mkdir -p context-lake
   : > context-lake/.gitkeep
   git add context-lake/.gitkeep
   ```

4. Delete `.gitmodules` if it lists nothing else, and drop `.gitmodules` from
   `.templatesyncignore` (keep the `context-lake` line):

   ```bash
   git rm -f .gitmodules
   ```

5. Commit the result with a message such as
   `chore(lake): replace the context-lake submodule with an empty folder`.

6. Optional: put the backup files back as ordinary files and commit them, or keep a separate
   lake repository elsewhere and point your agent rules at it. Do not clone it into
   `context-lake/`. The `no-lake-gitlink` pre-commit hook refuses a commit that records a
   nested repository there and prints the commands that fix it.

## Check

```bash
test ! -e .gitmodules
git ls-files -s context-lake        # no line starts with 160000
git clone --recurse-submodules . /tmp/migrated-check && ls -a /tmp/migrated-check/context-lake
```

The clone needs no credentials and `context-lake/` exists.

## After the next template sync

Template sync never touches `context-lake/` or your `pyproject.toml`. It brings the new hook
(`scripts/no-lake-gitlink.sh`), the reworded rules and the session hook that reports an empty
lake once. Review that pull request as usual.

## Why the submodule went

See change `0005-one-template-every-surface`, which supersedes `0001-connect-context-lake`.
