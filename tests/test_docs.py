"""Docs must name what the package really ships."""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _project() -> dict[str, object]:
    return tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]  # type: ignore[no-any-return]


def _git_source() -> str:
    urls = _project()["urls"]
    assert isinstance(urls, dict)
    return f"git+{urls['Source']}"


def test_mcp_doc_names_the_real_console_script() -> None:
    project = _project()
    scripts = project["scripts"]
    assert isinstance(scripts, dict)
    (cli,) = scripts
    spec = f"{project['name']}[mcp] @ {_git_source()}"
    doc = (ROOT / "docs" / "MCP.md").read_text()
    assert f'uvx --from "{spec}" {cli} mcp' in doc
    assert f'"args": ["--from", "{spec}", "{cli}", "mcp"]' in doc


def test_readme_lists_every_install_path() -> None:
    readme = (ROOT / "README.md").read_text()
    name = _project()["name"]
    git = _git_source()
    for command in (
        f'uv tool install "{name}[all] @ {git}"',
        f'uvx --from "{name}[mcp] @ {git}"',
        f'pip install "{name}[all] @ {git}"',
        f'uv tool install "{name}[all]"',
        f"brew install espin086/tap/{name}",
        f"docker run --rm espin086/{name}",
    ):
        assert command in readme, command
    for extra in ("`api`", "`mcp`", "`tui`", "`all`"):
        assert extra in readme
    releasing = (ROOT / "docs" / "RELEASING.md").read_text()
    assert "BREW_TAP_TOKEN" in releasing
    assert "BREW_TAP=" in releasing


RUNBOOKS = Path(__file__).resolve().parents[1] / "docs" / "runbooks"
RUNBOOK_NAMES = ["deploy", "rollback", "incident", "rotate-secret", "release"]
EXTERNAL_TOOLS = {"git", "gh", "curl", "docker", "uv"}


def _code_commands(text: str) -> list[str]:
    blocks = re.findall(r"```(?:bash|sh)?\n(.*?)```", text, re.S)
    return [ln.strip() for b in blocks for ln in b.splitlines() if ln.strip()]


def test_runbooks_have_required_sections() -> None:
    assert (RUNBOOKS / "README.md").exists()
    assert (RUNBOOKS / "TEMPLATE.md").exists()
    for name in [*RUNBOOK_NAMES, "TEMPLATE"]:
        text = (RUNBOOKS / f"{name}.md").read_text()
        for section in ("Symptom", "Impact", "Check", "Fix", "Verify", "Escalate"):
            assert f"\n## {section}\n" in text, (name, section)
        line = re.search(r"^\*\*Last exercised:\*\* (.+)$", text, re.M)
        assert line, name
        claim = line.group(1)
        assert claim.startswith("not yet exercised") or re.match(
            r"\d{4}-\d{2}-\d{2}, [\w ]+", claim
        ), (name, claim)
    index = (RUNBOOKS / "README.md").read_text()
    for name in RUNBOOK_NAMES:
        assert f"({name}.md)" in index, name


def test_runbook_commands_exist() -> None:
    root = RUNBOOKS.parents[1]
    makefile = (root / "Makefile").read_text()
    targets = set(re.findall(r"^([a-z][\w-]*):", makefile, re.M))
    compose = (root / "compose.yaml").read_text()
    cli = (root / "src" / "rodents" / "cli" / "main.py").read_text()
    for name in [*RUNBOOK_NAMES, "TEMPLATE"]:
        for cmd in _code_commands((RUNBOOKS / f"{name}.md").read_text()):
            words = cmd.split()
            if words[0] == "make":
                assert words[1] in targets, (name, cmd)
            elif words[0] == "rodents":
                assert words[1] == "--version" or f"def {words[1]}(" in cli, (name, cmd)
            elif words[:3] == ["uv", "run", "python"]:
                assert (root / words[3]).exists(), (name, cmd)
            elif words[:2] == ["docker", "compose"]:
                services = set(re.findall(r"^  (\w+):$", compose, re.M))
                assert services & set(words), (name, cmd)
            else:
                assert words[0] in EXTERNAL_TOOLS, (name, cmd)


def test_quickstart_stages_and_proof_commands() -> None:
    text = (ROOT / "QUICKSTART.md").read_text()
    stages = re.split(r"^## (Stage \d+: .+)$", text, flags=re.M)[1:]
    titles = stages[0::2]
    bodies = stages[1::2]
    assert titles == ["Stage 1: Install", "Stage 2: Run locally", "Stage 3: See a trace"]
    for title, body in zip(titles, bodies, strict=True):
        assert "Expected output" in body, title
        last_block = re.findall(r"```(\w+)\n(.*?)```", body, re.S)[-1]
        assert last_block[0] == "text" and last_block[1].strip(), title
    ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text()
    assert "quickstart:" in ci
    for command in ("uv sync --locked --all-extras", "rodents.status().summary", "/healthz"):
        assert command in text and command in ci, command
