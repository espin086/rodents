"""Development, CI and the image all install from the committed lock."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_makefile_and_ci_install_from_the_lock() -> None:
    tracked = subprocess.run(
        ["git", "ls-files", "uv.lock"],
        cwd=REPO_ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.split()
    assert tracked == ["uv.lock"]

    makefile = (REPO_ROOT / "Makefile").read_text()
    assert "uv sync --locked --all-extras" in makefile
    assert "uv build" in makefile
    assert "uv export --locked" in makefile
    assert "pip freeze" not in makefile
    assert "python -m build" not in makefile

    ci = (REPO_ROOT / ".github" / "workflows" / "ci.yml").read_text()
    assert "uv lock --check" in ci
    assert "uv sync --locked --all-extras" in ci
    assert "pip install -e" not in ci
    assert "lock-check" in ci

    release = (REPO_ROOT / ".github" / "workflows" / "release.yml").read_text()
    assert "uv build" in release
    assert "python -m build" not in release


def test_dockerfile_uses_uv_sync_locked_and_no_pip() -> None:
    dockerfile = (REPO_ROOT / "Dockerfile").read_text()
    assert "uv sync --locked --no-dev --no-editable --all-extras" in dockerfile
    assert "COPY --from=build /opt/venv /opt/venv" in dockerfile
    assert "pip install" not in dockerfile
    assert "pip3 install" not in dockerfile
    assert dockerfile.count("\nFROM ") == 2, "build and runtime stages"
    assert "USER 10001:10001" in dockerfile.split("AS runtime", 1)[1]


def test_compose_api_service_binds_explicitly() -> None:
    compose = (REPO_ROOT / "compose.yaml").read_text()
    api = compose.split("\n  api:", 1)[1]
    assert '["serve", "--host", "0.0.0.0", "--port", "8000"]' in api
    assert '"127.0.0.1:8000:8000"' in api, "publish on host loopback only"


def _workflows() -> dict[str, dict[object, object]]:
    import yaml

    folder = REPO_ROOT / ".github" / "workflows"
    return {p.name: yaml.safe_load(p.read_text()) for p in sorted(folder.glob("*.yml"))}


def test_workflows_declare_permissions_and_pin_actions() -> None:
    sha_pin = re.compile(r"^[\w.-]+/[\w./-]+@[0-9a-f]{40}$")
    for name, wf in _workflows().items():
        jobs = wf["jobs"]
        assert isinstance(jobs, dict)
        assert "permissions" in wf or all("permissions" in j for j in jobs.values()), name
        # A fork-triggered workflow with secrets or a PR checkout would run untrusted code.
        triggers = wf.get(True, wf.get("on"))  # YAML reads a bare `on` key as True
        if isinstance(triggers, dict) and "pull_request_target" in triggers:
            assert "actions/checkout" not in (REPO_ROOT / ".github/workflows" / name).read_text()
            assert "secrets." not in (REPO_ROOT / ".github/workflows" / name).read_text()
        for job in jobs.values():
            uses = [job["uses"]] if "uses" in job else []
            uses += [s["uses"] for s in job.get("steps", []) if "uses" in s]
            for ref in uses:
                if ref.startswith("./"):
                    continue
                assert sha_pin.match(ref), (name, ref)
    for path in (REPO_ROOT / ".github" / "workflows").glob("*.yml"):
        for line in path.read_text().splitlines():
            if "uses:" in line and "@" in line and not line.strip().startswith("#"):
                assert re.search(r"@[0-9a-f]{40} # \S+", line), (path.name, line.strip())


def test_compose_has_observability_profile() -> None:
    import yaml

    compose = yaml.safe_load((REPO_ROOT / "compose.yaml").read_text())
    lgtm = compose["services"]["lgtm"]
    assert lgtm["profiles"] == ["observability"]
    assert lgtm["image"].startswith("grafana/otel-lgtm")
    for port in lgtm["ports"]:
        assert port.startswith("127.0.0.1:"), "publish on host loopback only"
    assert {p.split(":")[1] for p in lgtm["ports"]} >= {"3000", "4318"}
    others = [s for name, s in compose["services"].items() if name != "lgtm"]
    assert all("profiles" not in s for s in others), "default `up` must not start the stack"
    docs = (REPO_ROOT / "docs" / "OBSERVABILITY.md").read_text()
    assert "docker compose --profile observability up -d lgtm" in docs
    assert "http://127.0.0.1:3000" in docs
