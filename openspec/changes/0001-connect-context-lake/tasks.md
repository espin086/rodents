# Tasks

- [x] Add `.gitmodules` and mode-160000 gitlink to the published lake commit; verify URL and SHA.
- [x] Document initialization and missing access; verify context entry links resolve.
- [x] Prevent review jobs fetching the private lake; validate workflow and fallback guidance.
- [x] Validate OpenSpec, repository checks, initialized-lake packaging, and a fresh submodule checkout.

Validation: fresh remote submodule clone succeeded and HEAD matches
`1faab36781b4c777445496a3d3fe8e4748d4bbca`. `make check` passed (35 tests,
100% package coverage, lint/format, mypy, two OpenSpec changes). Built the sdist
with the lake initialized, then built the wheel from that sdist; both exclude
private context and Git metadata and pass `twine check --strict`.
Parsed review workflow YAML and verified all three checkouts disable submodules.

Delivery: push a branch and open a PR against `feat/template-foundation`.
The foundation PR must land before the complete template is available from `main`.
