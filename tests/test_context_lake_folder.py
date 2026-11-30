"""The context lake is a plain, empty folder, never a submodule."""

from __future__ import annotations

import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def tracked(*args: str) -> list[str]:
    out = subprocess.run(
        ["git", "ls-files", *args],
        cwd=REPO_ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return out.splitlines()


def test_no_gitmodules_and_no_gitlink() -> None:
    assert not (REPO_ROOT / ".gitmodules").exists()
    staged = subprocess.run(
        ["git", "ls-files", "-s", "context-lake"],
        cwd=REPO_ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    assert "160000" not in staged
    assert ".gitmodules" not in (REPO_ROOT / ".templatesyncignore").read_text()


def test_only_gitkeep_is_tracked_and_it_is_empty() -> None:
    assert tracked("context-lake") == ["context-lake/.gitkeep"]
    assert (REPO_ROOT / "context-lake" / ".gitkeep").stat().st_size == 0


def _git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def _lake_repo(tmp_path: Path, *, nested: bool) -> Path:
    repo = tmp_path / "proj"
    (repo / "context-lake").mkdir(parents=True)
    _git(repo, "init", "-q", "-b", "work")
    _git(repo, "config", "user.email", "t@t")
    _git(repo, "config", "user.name", "t")
    (repo / "context-lake" / ".gitkeep").write_bytes(b"")
    if nested:
        lake = repo / "context-lake"
        (lake / ".gitkeep").unlink()
        _git(lake, "init", "-q", "-b", "work")
        _git(lake, "config", "user.email", "t@t")
        _git(lake, "config", "user.name", "t")
        (lake / "page.md").write_text("page\n")
        _git(lake, "add", "-A")
        _git(lake, "commit", "-qm", "lake")
    _git(repo, "add", "context-lake")
    return repo


def _run_hook(repo: Path) -> subprocess.CompletedProcess[str]:
    script = REPO_ROOT / "scripts" / "no-lake-gitlink.sh"
    return subprocess.run(
        ["bash", str(script)],
        cwd=repo,
        capture_output=True,
        text=True,
    )


def test_gitlink_at_lake_path_fails_the_hook(tmp_path: Path) -> None:
    bad = _run_hook(_lake_repo(tmp_path / "bad", nested=True))
    assert bad.returncode == 1
    assert "git rm --cached context-lake" in bad.stderr


def test_gitkeep_only_lake_passes_the_hook(tmp_path: Path) -> None:
    assert _run_hook(_lake_repo(tmp_path / "good", nested=False)).returncode == 0


def test_hook_is_registered_in_pre_commit_config() -> None:
    config = (REPO_ROOT / ".pre-commit-config.yaml").read_text()
    assert "id: no-lake-gitlink" in config
