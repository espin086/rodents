# Local parity with CI. `make check` is the whole PR gate.
.PHONY: install hooks lint typecheck test build docker audit openspec harness check

install:
	uv sync --locked --all-extras && uv run pre-commit install --hook-type pre-commit --hook-type pre-push

hooks:
	uv run pre-commit run --all-files --hook-stage pre-commit
	uv run pre-commit run --all-files --hook-stage pre-push

lint:
	uv run ruff check . && uv run ruff format --check .

typecheck:
	uv run mypy

test:
	uv run pytest -m "not network" --cov --cov-report=term-missing --cov-fail-under=85

build:
	uv build && uv run twine check --strict dist/*

docker:
	docker build -t espin086/rodents:local . && docker run --rm espin086/rodents:local --version

audit:
	uv export --locked --no-dev --all-extras --no-emit-project --no-hashes -o requirements-audit.txt && uv run pip-audit --strict --disable-pip --no-deps -r requirements-audit.txt

openspec:
	openspec validate --all

harness:
	bash scripts/check-agent-links.sh

check: lint typecheck test openspec harness
