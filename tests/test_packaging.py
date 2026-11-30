"""Packaging invariants: version format and pyproject coherence."""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tarfile
import tomllib
import zipfile
from pathlib import Path

import pytest

from rodents import __version__

REPO_ROOT = Path(__file__).resolve().parents[1]

# Must match VERSION_RE in .github/scripts/check_release.py.
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+(?:(?:a|b|rc)\d+)?(?:\.dev\d+)?$")


def test_version_is_semver() -> None:
    assert VERSION_RE.match(__version__), __version__


def test_version_regex_matches_release_script() -> None:
    script = (REPO_ROOT / ".github" / "scripts" / "check_release.py").read_text()
    assert VERSION_RE.pattern in script


def test_pyproject_points_at_about() -> None:
    data = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text())
    assert data["tool"]["hatch"]["version"]["path"] == "src/rodents/__about__.py"
    assert data["project"]["name"] == "rodents"


def test_changelog_mentions_current_version() -> None:
    changelog = (REPO_ROOT / "CHANGELOG.md").read_text()
    assert f"## [{__version__}]" in changelog, (
        f"CHANGELOG.md has no section for {__version__}; add one before releasing"
    )


def test_lake_files_are_not_in_wheel_or_sdist(tmp_path: Path) -> None:
    tracked = subprocess.run(
        ["git", "ls-files"],
        cwd=REPO_ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.splitlines()
    tree = tmp_path / "tree"
    for rel in tracked:
        src = REPO_ROOT / rel
        if src.is_file() and not src.is_symlink():
            (tree / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, tree / rel)
    (tree / "context-lake" / "decisions").mkdir(parents=True, exist_ok=True)
    (tree / "context-lake" / "README.md").write_text("# index\n")
    (tree / "context-lake" / "decisions" / "storage.md").write_text("# decision\n")
    out = tmp_path / "dist"
    subprocess.run(
        [sys.executable, "-m", "hatchling", "build", "-d", str(out), "-t", "wheel", "-t", "sdist"],
        cwd=tree,
        check=True,
        capture_output=True,
    )
    names: list[str] = []
    for wheel in out.glob("*.whl"):
        with zipfile.ZipFile(wheel) as z:
            names += z.namelist()
    for sdist in out.glob("*.tar.gz"):
        with tarfile.open(sdist) as t:
            names += t.getnames()
    assert any(n.endswith("cli/main.py") for n in names), "build produced no package files"
    assert any(n.endswith("tui/app.tcss") for n in names), "the terminal UI stylesheet is missing"
    assert not [n for n in names if "context-lake" in n or n.endswith("storage.md")]


def test_lake_folder_is_excluded_from_the_image_context() -> None:
    lines = (REPO_ROOT / ".dockerignore").read_text().splitlines()
    assert "context-lake" in lines


@pytest.fixture(scope="module")
def wheel_metadata(tmp_path_factory: pytest.TempPathFactory) -> str:
    out = tmp_path_factory.mktemp("wheel")
    subprocess.run(
        [sys.executable, "-m", "hatchling", "build", "-d", str(out), "-t", "wheel"],
        cwd=REPO_ROOT,
        check=True,
        capture_output=True,
    )
    wheel = next(out.glob("*.whl"))
    with zipfile.ZipFile(wheel) as z:
        name = next(n for n in z.namelist() if n.endswith(".dist-info/METADATA"))
        return z.read(name).decode()


def test_license_expression_and_files(wheel_metadata: str) -> None:
    project = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text())["project"]
    assert project["license"] == "MIT"
    assert "LICENSE" in project["license-files"]
    assert not [c for c in project["classifiers"] if c.startswith("License ::")]
    assert "License-Expression: MIT" in wheel_metadata


def test_dev_tools_are_a_dependency_group_not_an_extra(wheel_metadata: str) -> None:
    data = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text())
    assert "pytest>=9.1.1" in data["dependency-groups"]["dev"]
    assert "dev" not in data["project"]["optional-dependencies"]
    assert "Provides-Extra: dev" not in wheel_metadata


def test_extras_are_api_mcp_tui_all(wheel_metadata: str) -> None:
    extras = re.findall(r"^Provides-Extra: (.+)$", wheel_metadata, re.M)
    assert sorted(extras) == ["all", "api", "mcp", "otel", "tui"]
    for dep in ("fastapi", "uvicorn", "mcp", "textual"):
        assert re.search(rf"^Requires-Dist: {dep}>=[^;]+; extra == 'all'$", wheel_metadata, re.M)


def test_console_script_is_declared() -> None:
    data = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text())
    assert data["project"]["scripts"] == {"rodents": "rodents.cli.main:app"}
    ci = (REPO_ROOT / ".github" / "workflows" / "ci.yml").read_text()
    assert "install-smoke:" in ci
    assert "uv tool install" in ci
    assert "rodents" in ci.split("install-smoke:", 1)[1].split("docker:", 1)[0]
