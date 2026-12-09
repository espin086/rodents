"""The README opens with identity and evidence, and every badge is backed by the repository."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text()

BADGE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")


def _split() -> tuple[str, str]:
    """The text before the 'Built with' label (identity and status) and the logo row after it."""
    head, _, rest = README.partition("**Built with**")
    assert rest, "README needs a 'Built with' label"
    logos = rest.split("\n## ", 1)[0]
    return head, logos


def test_first_screen_order() -> None:
    """Value first: banner, value sentence and live status, then why, what, and only then setup."""
    first_heading = README.index("\n## ")
    screen = README[:first_heading]
    banner = screen.index("docs/assets/banner.svg")
    sentence = screen.index("**Keeps your computer awake")
    ci_badge = screen.index("workflows/ci.yml/badge.svg")
    last_status = screen.index("img.shields.io/github/license")
    assert banner < sentence < ci_badge < last_status
    assert (ROOT / "docs" / "assets" / "banner.svg").exists()
    assert "\n# " not in screen, "the banner is the title; no heading above the first screen"
    assert "```" not in screen, "the first screen has no commands; setup lives in Get started"
    for name in ("CI", "Coverage", "CodeQL", "License"):
        assert f"![{name}]" in screen, name
    assert "Deploy to" not in README, "rodents drives a desktop; there is nothing to deploy"


def test_value_sentence_short_and_outcomes_table_has_no_function_names() -> None:
    sentence = re.search(r"^\*\*(Keeps your computer awake[^\n]*)\*\*$", README, re.M)
    assert sentence, "the bold value sentence is missing"
    assert len(sentence.group(1).split()) < 35
    table = README.split("## What you can do with it", 1)[1].split("\n## ", 1)[0]
    assert "`" not in table, "the outcomes table names no functions or commands"
    assert "\u2014" not in README


def test_sections_follow_the_readme_standard() -> None:
    headings = [line[3:] for line in README.splitlines() if line.startswith("## ")]
    order = [
        "Why it matters",
        "What you can do with it",
        "See it in action",
        "Get started",
        "How it works",
        "Status and roadmap",
        "For developers",
        "License",
    ]
    assert [h for h in headings if h in order] == order, headings
    assert README.index("## Get started") < README.index("pip install rodents")
    assert README.index("## How it works") < README.index("**Built with**")
    assert (ROOT / "docs" / "README-STANDARD.md").exists()


def test_every_workflow_badge_has_a_workflow() -> None:
    head, _ = _split()
    seen = set()
    for _alt, url in BADGE.findall(head):
        match = re.search(r"/actions/workflows/([\w.-]+\.yml)/badge\.svg", url)
        if match:
            seen.add(match.group(1))
            assert (ROOT / ".github" / "workflows" / match.group(1)).exists(), url
    assert {"ci.yml", "codeql.yml"} <= seen


def test_no_static_status_claims() -> None:
    head, _ = _split()
    claims = re.compile(r"passing|passed|failing|secure|100%|verified|stable|certified", re.I)
    for alt, url in BADGE.findall(head):
        assert "img.shields.io/badge/" not in url, f"static status badge: {alt}"
        assert not claims.search(url), f"{alt} states a fixed result: {url}"
    coverage = next(url for alt, url in BADGE.findall(head) if alt == "Coverage")
    assert "img.shields.io/endpoint" in coverage
    assert "badges%2Fcoverage.json" in coverage


# Each logo names a tool and the file that shows the repository uses it.
TOOLING = {
    "Python": ("pyproject.toml", "requires-python"),
    "uv": ("uv.lock", "version"),
    "Typer": ("pyproject.toml", "typer"),
    "Textual": ("pyproject.toml", '"textual>='),
    "Docker": ("Dockerfile", "FROM"),
    "OpenTelemetry": ("pyproject.toml", "opentelemetry-api"),
    "Ruff": ("pyproject.toml", "[tool.ruff]"),
    "pre-commit": (".pre-commit-config.yaml", "repos:"),
    "OpenSpec": ("openspec/config.yaml", "schema"),
    "GitHub Actions": (".github/workflows/ci.yml", "jobs:"),
    "Terraform": ("deploy", ""),
}


def test_built_with_logos_match_real_tooling() -> None:
    _, logos = _split()
    names = [alt for alt, _url in BADGE.findall(logos)]
    assert names, "no logos found"
    for name in names:
        assert name in TOOLING, f"{name} is not a tool this repository uses"
        path, needle = TOOLING[name]
        target = ROOT / path
        assert target.exists(), f"{name}: {path} is missing"
        if target.is_file():
            assert needle in target.read_text(), f"{name}: {needle!r} not in {path}"
    if not (ROOT / "deploy").exists():
        assert "Terraform" not in names


def test_scorecard_badge_only_with_workflow() -> None:
    workflow = ROOT / ".github" / "workflows" / "scorecard.yml"
    assert workflow.exists()
    text = workflow.read_text()
    assert "github.event.repository.private" in text, "must skip itself while private"
    assert "publish_results: true" in text
    # The README carries no badge before a result is published, so none without the workflow.
    assert "securityscorecards" not in README or workflow.exists()
    releasing = (ROOT / "docs" / "RELEASING.md").read_text()
    assert "api.securityscorecards.dev/projects/github.com/espin086/rodents/badge" in releasing
