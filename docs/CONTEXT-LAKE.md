# Context lake

`context-lake/` is a plain folder in this template. It holds one empty file, `.gitkeep`, so Git
tracks the folder. It is not a submodule, a clone needs no access to any other repository, and
an empty folder is a normal state.

## What goes in it

Design memory for the project: decisions, rules, templates, prior art. The template takes no
position on how to fill it. Two common choices:

- Copy the pages in and commit them. Put a `README.md` at the top as the index.
- Keep a separate lake repository elsewhere and point agents at it from your own rules. Do not
  clone it into this folder: a nested repository is staged as a gitlink, and the
  `no-lake-gitlink` pre-commit hook refuses that commit and prints the fix.

## How the harness uses it

- With no pages, the session hook says once that the project has no lake pages, and
  `lake-lookup.sh` stays silent.
- With `context-lake/README.md`, the rule `.claude/rules/context-lake-first.md` directs agents to
  read it as the index before a design decision and to cite the page they used.
- Automated review reads the folder only from its own checkout. It reports lake conformance as
  unavailable when no pages exist.

## What never leaves the folder

The folder is excluded from the wheel and the sdist (`pyproject.toml`), from the image
(`.dockerignore`) and from template sync (`.templatesyncignore`). Never put local databases,
embeddings or credentials in it.

## Coming from the old submodule

See [MIGRATING.md](MIGRATING.md).
