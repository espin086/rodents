"""Each .claude hook runs with fixture JSON and behaves as the harness spec says."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
HOOKS = REPO_ROOT / ".claude" / "hooks"


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=repo, check=True, capture_output=True, text=True
    ).stdout.strip()


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    r = tmp_path / "r"
    r.mkdir()
    git(r, "init", "-q", "-b", "main")
    git(r, "config", "user.email", "t@t")
    git(r, "config", "user.name", "t")
    (r / "openspec" / "changes").mkdir(parents=True)
    (r / "src").mkdir()
    (r / "f").write_text("x")
    git(r, "add", "-A")
    git(r, "commit", "-qm", "init")
    return r


def run_hook(name: str, repo: Path, payload: dict[str, object]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["bash", str(HOOKS / name)],
        cwd=repo,
        input=json.dumps(payload),
        capture_output=True,
        text=True,
    )


def edit(path: str) -> dict[str, object]:
    return {"tool_name": "Edit", "tool_input": {"file_path": path}}


def bash(command: str) -> dict[str, object]:
    return {"tool_name": "Bash", "tool_input": {"command": command}}


def test_guard_blocks_edit_on_main(repo: Path) -> None:
    p = run_hook("guard-main-branch.sh", repo, edit("f"))
    assert p.returncode == 2
    assert "main" in p.stderr


def test_guard_allows_on_branch(repo: Path) -> None:
    git(repo, "switch", "-qc", "feat/x")
    assert run_hook("guard-main-branch.sh", repo, edit("f")).returncode == 0


def test_guard_allows_readonly_bash_on_main(repo: Path) -> None:
    assert run_hook("guard-main-branch.sh", repo, bash("git status")).returncode == 0


def test_guard_blocks_commit_on_main(repo: Path) -> None:
    assert run_hook("guard-main-branch.sh", repo, bash("git commit -m x")).returncode == 2


def test_openspec_gate_reminds_without_change(repo: Path) -> None:
    p = run_hook("openspec-gate.sh", repo, edit(str(repo / "src" / "a.py")))
    assert p.returncode == 0
    assert "OpenSpec" in p.stdout


def test_openspec_gate_silent_with_change(repo: Path) -> None:
    (repo / "openspec" / "changes" / "0001-x").mkdir()
    p = run_hook("openspec-gate.sh", repo, edit(str(repo / "src" / "a.py")))
    assert p.returncode == 0
    assert p.stdout == ""


def test_session_context_reports_an_empty_lake_once(repo: Path) -> None:
    (repo / "context-lake").mkdir()
    (repo / "context-lake" / ".gitkeep").write_bytes(b"")
    p = run_hook("session-context.sh", repo, {})
    assert p.returncode == 0
    assert p.stdout.count("no lake pages") == 1
    assert "missing" not in p.stdout
    assert "submodule" not in p.stdout
    assert "branch=main" in p.stdout


def test_lake_lookup_silent_without_lake(repo: Path) -> None:
    p = run_hook("lake-lookup.sh", repo, {"prompt": "where is the storage decision"})
    assert p.returncode == 0
    assert p.stdout == ""


def test_lake_lookup_returns_paths_only(repo: Path) -> None:
    lake = repo / "context-lake" / "decisions"
    lake.mkdir(parents=True)
    (repo / "context-lake" / "README.md").write_text("# index\n")
    (lake / "storage.md").write_text("# Storage decision\nWe use sqlite for storage.\n")
    p = run_hook("lake-lookup.sh", repo, {"prompt": "what did we decide about storage"})
    assert "context-lake/decisions/storage.md" in p.stdout
    assert "sqlite" not in p.stdout


def test_stop_checklist_reminds(repo: Path) -> None:
    (repo / "src" / "a.py").write_text("x")
    p = run_hook("stop-checklist.sh", repo, {})
    assert "CHANGELOG" in p.stdout
    assert "openspec" in p.stdout


def _pr_denied(repo: Path, payload: dict[str, object]) -> bool:
    p = run_hook("pr-issue-link.sh", repo, payload)
    assert p.returncode == 0, p.stderr
    if not p.stdout.strip():
        return False
    return bool(json.loads(p.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny")


def test_pr_create_without_closing_keyword_is_denied(repo: Path) -> None:
    assert _pr_denied(repo, bash('gh pr create --title x --body "tidy"'))
    assert _pr_denied(repo, bash('gh pr create --title x --body "Refs #12"'))
    assert _pr_denied(repo, bash('cd r && gh pr create --body "tidy"'))
    mcp = "mcp__github__create_pull_request"
    assert _pr_denied(repo, {"tool_name": mcp, "tool_input": {"body": "tidy"}})


def test_pr_create_with_closing_keyword_passes(repo: Path) -> None:
    assert not _pr_denied(repo, bash('gh pr create --title x --body "Closes #12"'))
    heredoc = "gh pr create --body \"$(cat <<'EOF'\nWhy\n\nFixes org/repo#4\nEOF\n)\""
    assert not _pr_denied(repo, bash(heredoc))
    assert not _pr_denied(repo, bash('gh issue create --body "hooks deny `gh pr create`"'))
    assert not _pr_denied(repo, bash("gh pr list"))
    mcp = "mcp__github__create_pull_request"
    assert not _pr_denied(repo, {"tool_name": mcp, "tool_input": {"body": "Closes #1"}})


def test_pr_create_with_body_file_closing_keyword_passes(repo: Path) -> None:
    (repo / "ok.md").write_text("Closes #7\n")
    (repo / "bad.md").write_text("Summary\n")
    assert not _pr_denied(repo, bash("gh pr create -t x -F ok.md"))
    assert _pr_denied(repo, bash("gh pr create -t x --body-file=bad.md"))


def test_pr_issue_link_hook_runs_in_claude_and_codex() -> None:
    claude = json.loads((REPO_ROOT / ".claude" / "settings.json").read_text())
    codex = json.loads((REPO_ROOT / ".codex" / "hooks.json").read_text())
    for config in (claude, codex):
        commands = [h["command"] for e in config["hooks"]["PreToolUse"] for h in e["hooks"]]
        assert any("pr-issue-link.sh" in c for c in commands)


def test_pr_issue_link_hook_leaves_an_unreadable_body_file_to_ci(repo: Path) -> None:
    p = run_hook("pr-issue-link.sh", repo, bash("gh pr create --body-file $UNSET_DIR/body.md"))
    decision = json.loads(p.stdout)["hookSpecificOutput"]
    assert "permissionDecision" not in decision
    assert "could not read the PR body file" in decision["additionalContext"]


def test_no_organization_names_outside_change_history() -> None:
    names = (
        "AI-Solutions" + "-Lab-LLC",
        "aisolutions" + "lab",
        "AI" + "SL",
        "AI Solutions" + " Lab",
    )
    pattern = "|".join(names)
    out = subprocess.run(
        [
            "git",
            "grep",
            "-l",
            "-i",
            "-E",
            pattern,
            "--",
            ".",
            ":!openspec/changes",
            ":!CHANGELOG.md",
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    assert out.returncode == 1, f"former organization still named in:\n{out.stdout}"


def test_session_context_points_at_the_lake_index_when_present(repo: Path) -> None:
    (repo / "context-lake").mkdir()
    (repo / "context-lake" / "README.md").write_text("# index\n")
    p = run_hook("session-context.sh", repo, {})
    assert "context-lake/README.md" in p.stdout
    assert "no lake pages" not in p.stdout


def test_lake_lookup_is_silent_when_folder_is_empty(repo: Path) -> None:
    (repo / "context-lake").mkdir()
    (repo / "context-lake" / ".gitkeep").write_bytes(b"")
    p = run_hook("lake-lookup.sh", repo, {"prompt": "where is the storage decision"})
    assert p.returncode == 0
    assert p.stdout == ""


def test_no_submodule_instructions_remain() -> None:
    scanned = [REPO_ROOT / "AGENTS.md", REPO_ROOT / "openspec" / "config.yaml"]
    for folder in (".claude", ".agents", "docs"):
        scanned += [f for f in (REPO_ROOT / folder).rglob("*") if f.is_file()]
    offenders = []
    for f in scanned:
        if f.name == "MIGRATING.md":
            continue
        text = f.read_text(errors="ignore")
        if re.search(r"git submodule|submodule (update|pointer)|bump the submodule", text, re.I):
            offenders.append(str(f.relative_to(REPO_ROOT)))
    assert not offenders, offenders


def test_startup_budget_under_150_lines(repo: Path) -> None:
    """The text every session reads first: AGENTS.md, CLAUDE.md and the session hook output.

    Path-scoped rules load on demand and are not counted; the always-on rules are counted
    separately in the change's report, not capped here.
    """
    agents = (REPO_ROOT / "AGENTS.md").read_text()
    claude = (REPO_ROOT / "CLAUDE.md").read_text()
    hook = run_hook("session-context.sh", repo, {}).stdout
    total = len(agents.splitlines()) + len(claude.splitlines()) + len(hook.splitlines())
    assert total < 150, f"startup text is {total} lines"
    head = " ".join(agents.splitlines()[:4])
    assert all(name in head for name in ("cli/", "rest/", "mcp_server/"))
    layering = (REPO_ROOT / ".claude" / "rules" / "layering.md").read_text()
    assert all(name in layering for name in ("cli/", "rest/", "mcp_server/"))


FORMATTER_FILES = [
    "AGENTS.md",
    "CONTRIBUTING.md",
    "openspec/config.yaml",
    ".pre-commit-config.yaml",
    ".github/pull_request_template.md",
    ".github/workflows/ci.yml",
    "Makefile",
]


def test_one_formatter_named_everywhere() -> None:
    """Ruff is the only formatter: no Black or isort anywhere an agent or CI reads."""
    texts = {name: (REPO_ROOT / name).read_text() for name in FORMATTER_FILES}
    texts.update({p.name: p.read_text() for p in (REPO_ROOT / ".claude" / "rules").glob("*.md")})
    for name, text in texts.items():
        assert not re.search(r"\b(black|isort)\b", text, re.IGNORECASE), name
    assert "ruff format" in texts["AGENTS.md"]
    assert "ruff format" in texts["CONTRIBUTING.md"]
    assert "Ruff" in texts[".github/pull_request_template.md"]
    assert "ruff-format" in texts[".pre-commit-config.yaml"]
    assert "ruff format --check" in texts[".github/workflows/ci.yml"]
    pyproject = (REPO_ROOT / "pyproject.toml").read_text()
    assert re.search(r"^line-length = 100$", pyproject, re.MULTILINE)
    assert '"I"' in pyproject


def _precommit() -> dict[str, object]:
    import yaml

    data = yaml.safe_load((REPO_ROOT / ".pre-commit-config.yaml").read_text())
    assert isinstance(data, dict)
    return data


def _hooks() -> dict[str, dict[str, object]]:
    found: dict[str, dict[str, object]] = {}
    for repo in _precommit()["repos"]:  # type: ignore[attr-defined]
        for hook in repo["hooks"]:
            found[hook["id"]] = hook
    return found


DESIGN_D4_HOOKS = {
    "check-added-large-files",
    "check-merge-conflict",
    "check-toml",
    "check-yaml",
    "detect-private-key",
    "end-of-file-fixer",
    "mixed-line-ending",
    "trailing-whitespace",
    "no-commit-to-branch",
    "ruff-check",
    "ruff-format",
    "actionlint",
    "hadolint-docker",
    "gitleaks",
    "mypy",
    "no-lake-gitlink",
    "openspec-validate",
    "terraform_fmt",
    "terraform_tflint",
    "shellcheck",
    "uv-lock",
    "markdown-relative-links",
    "check-github-workflows",
    "check-github-issue-forms",
}


def test_hook_inventory_matches_design() -> None:
    assert set(_hooks()) == DESIGN_D4_HOOKS


def test_every_hook_is_pinned() -> None:
    for repo in _precommit()["repos"]:  # type: ignore[attr-defined]
        if repo["repo"] == "local":
            continue
        rev = str(repo["rev"])
        assert rev not in {"main", "master", "HEAD", "latest"}, repo["repo"]
        assert re.fullmatch(r"v?\d+(\.\d+)+|[0-9a-f]{40}", rev), (repo["repo"], rev)


def test_slow_hooks_run_at_push() -> None:
    hooks = _hooks()
    for slow in ("mypy", "terraform_tflint"):
        assert hooks[slow]["stages"] == ["pre-push"], slow
    assert _precommit()["default_stages"] == ["pre-commit"]
    for fast in ("ruff-check", "ruff-format", "shellcheck", "openspec-validate"):
        assert "stages" not in hooks[fast], fast
    makefile = (REPO_ROOT / "Makefile").read_text()
    assert "hooks:" in makefile
    assert "--hook-stage pre-push" in makefile
    ci = (REPO_ROOT / ".github" / "workflows" / "ci.yml").read_text()
    assert "pre-commit run --all-files --hook-stage pre-commit" in ci
    assert "pre-commit run --all-files --hook-stage pre-push" in ci
