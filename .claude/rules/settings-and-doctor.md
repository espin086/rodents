---
paths: ["src/**", "tests/**"]
---
# Settings declared once; doctor checks everything

Contract in `openspec/changes/0003-settings-and-doctor/` (specs `settings-registry`, `doctor`, `secrets`).
Planned: the files and tests named below land with change 0003; until then this rule guides, not enforces.

- Every configurable value is one `Setting` in `settings.py`; `init`, `doctor`, `config` and
  `secrets` derive from it. Never read `os.environ` elsewhere; the architecture test fails.
- Cloud, provider or storage added → register its doctor `Check` in the same change; a test
  asserts every setting and provider has one. A `fail` without a `fix_hint` cannot be built.
- Secrets: `key`/`token`/`secret`/`password` in the name; redacted at the formatter; entered
  only by no-echo prompt or stdin (`secrets set <key>`), never argv; `doctor --fix` never
  touches one. Config file is `0600`. Reports say `present`/`missing`, never a value.
- Health = doctor. The container `HEALTHCHECK` and any `/health` run `run_checks()`.
- Exit codes: doctor `0` ok / `1` fail (`--strict` fails warnings); commands 2 usage, 3 config,
  4 provider, 5 insufficient data. Never a traceback for an anticipated failure.
