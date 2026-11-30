"""``scripts/brew_formula.py`` is a pure render checked against a known answer."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures" / "brew"


def _load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("brew_formula", ROOT / "scripts/brew_formula.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


brew = _load()

INPUTS = {
    "name": "demo-tool",
    "description": "Demo CLI",
    "homepage": "https://example.com/demo",
    "license_id": "MIT",
    "cli": "demo",
    "sdist_url": "https://files.pythonhosted.org/packages/source/d/demo-tool/demo_tool-1.2.3.tar.gz",
    "sha256": "a" * 64,
}


def _render(requirements: str) -> str:
    return str(brew.render(requirements=requirements, **INPUTS))


def test_render_matches_known_answer() -> None:
    out = _render((FIXTURES / "requirements.txt").read_text())
    assert out == (FIXTURES / "demo-tool.rb").read_text()


@pytest.mark.parametrize(
    ("distribution", "expected"),
    [("rodents", "Rodents"), ("demo_tool", "DemoTool"), ("solo", "Solo")],
)
def test_class_name_is_camel_case_of_the_distribution(distribution: str, expected: str) -> None:
    assert brew.class_name(distribution) == expected


def test_requirements_carry_hashes() -> None:
    with pytest.raises(ValueError, match=r"without a hash: click==8\.2\.1"):
        _render("click==8.2.1\n")
    out = (FIXTURES / "demo-tool.rb").read_text()
    pins = [line for line in out.splitlines() if "==" in line]
    assert pins
    assert all("--hash=sha256:" in line for line in pins)


def test_main_reads_pyproject_and_prints(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "demo-tool"\ndescription = "Demo CLI"\nlicense = "MIT"\n'
        '[project.urls]\nHomepage = "https://example.com/demo"\n'
        '[project.scripts]\ndemo = "demo.cli:app"\n'
    )
    code = brew.main(
        [
            "--sdist-url",
            INPUTS["sdist_url"],
            "--sha256",
            INPUTS["sha256"],
            "--requirements",
            str(FIXTURES / "requirements.txt"),
        ],
        tmp_path,
    )
    assert code == 0
    assert capsys.readouterr().out == (FIXTURES / "demo-tool.rb").read_text()
