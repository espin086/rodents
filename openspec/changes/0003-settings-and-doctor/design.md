# 0003 — Design

## Shape (lifted from an earlier project, trimmed to the template)

```
src/<pkg>/
  settings.py     Setting + declare() + all_settings()      reads nothing; pure declarations
  config.py       Config: flag → env → file → default; 0600 file; display_value() masking
  doctor.py       Check registry, run_checks(), exit_code(); built-in checks
  secrets/
    base.py       SecretsBackend Protocol: get(key) -> str | None, set(key, value), names()
    file.py       the 0600 config-file adapter (default)
  cli/
    main.py       Typer app; --version; --format on data commands; exit-code mapping
    doctor.py     renders CheckReport rows; never computes a check
    settings.py   init, config set|show, secrets check|set|list
core/             untouched by this change; still imports no I/O
```

`settings.py` and `doctor.py` sit beside `core/`, not inside it: they declare, they do not
compute. `tests/architecture/test_layering.py` keeps `core/` pure; a new
`tests/architecture/test_settings.py` keeps `os.environ` out of everything but the
resolution chain.

## Decisions

| Question | Decision | Rejected |
|---|---|---|
| Where does a check's "how to fix it" live? | On the result: `CheckResult("fail", msg, fix_hint)`; constructing a fail without a hint raises | A separate docs table (rots) |
| How does `--fix` stay safe? | A `Check.fix` is optional, idempotent, returns what it did, and `Check.touches_secret` is asserted `False` for every check by a test | `--fix` that rewrites config values |
| Secret on the command line? | Never. `secrets set <key>` prompts without echo or reads stdin; `secrets set <key> <value>` is exit 2 | `--value` flag (lands in shell history) |
| Masking | Name rule + formatter redaction; `doctor --format json` shows `present`/`missing`, never a value; a sentinel test asserts it in every format | Per-call-site masking |
| Which settings does `init` ask? | Only `advanced=False` ones (an earlier project, change 0014); the rest through `config set` or `--advanced` | Asking everything |
| Env var prefix | `<PKG_UPPER>_` from `__about__`/package name; `scripts/rename.py` rewrites it; `standard=True` exempts `OTEL_*`-style names | A hard-coded prefix |
| Live validation | `Setting.validate_live` is one bounded request (5 s) run only by `doctor` and `init --verify`, skipped under `--offline` | Validating on every command |
| Exit codes | Doctor: 0 ok, 1 any fail (or warn with `--strict`). Commands: 2 usage, 3 config/credential, 4 provider, 5 insufficient data (layering rule) | A doctor-specific code |

## Categories and order

`runtime` → `configuration` → `settings` → `secrets` → `storage` → `providers` →
`deployment` → `cloud`. The last three are registered by 0004 and by a project's own data
layer; the registry only fixes the order so the report reads top-down from "is Python right"
to "is the hosted service healthy".

## Health is doctor

The container `HEALTHCHECK` (Dockerfile) runs `<cli> doctor --offline --strict --only
runtime,configuration,secrets`; a project with an API serves `/health` from the same
`run_checks()`. There is no second notion of health (an earlier project, change 0005, `test_health_is_doctor_not_a_second_notion`).
