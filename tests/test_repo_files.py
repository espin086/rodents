"""CODEOWNERS, issue forms and the pull request template match the workflow."""

from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
FORMS = ROOT / ".github" / "ISSUE_TEMPLATE"


def test_codeowners_has_default_and_area_owners() -> None:
    rules = {}
    for line in (ROOT / ".github" / "CODEOWNERS").read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            pattern, *owners = line.split()
            rules[pattern] = owners
    assert rules["*"], "a default owner"
    package = next(p.name for p in (ROOT / "src").iterdir() if (p / "__init__.py").exists())
    for area in ("/deploy/", "/.github/", "/openspec/", f"/src/{package}/telemetry.py"):
        assert rules[area], area
        assert all(o.startswith("@") for o in rules[area])


def test_issue_forms_are_valid_and_complete() -> None:
    names = {p.stem for p in FORMS.glob("*.yml")} - {"config"}
    assert {"bug", "change", "plan", "incident", "hosting"} <= names
    for name in names:
        form = yaml.safe_load((FORMS / f"{name}.yml").read_text())
        assert form["name"] and form["description"], name
        ids: list[str] = []
        for item in form["body"]:
            assert item["type"] in {"markdown", "input", "textarea", "dropdown", "checkboxes"}
            if item["type"] == "markdown":
                assert item["attributes"]["value"], name
                continue
            assert item["attributes"]["label"], name
            if item["type"] == "dropdown":
                assert item["attributes"]["options"], name
            ids.append(item["id"])
        assert len(ids) == len(set(ids)), f"{name} repeats an id"
        assert any(i["type"] != "markdown" for i in form["body"]), name
    config = yaml.safe_load((FORMS / "config.yml").read_text())
    assert config["blank_issues_enabled"] is False
    assert any("security" in link["url"] for link in config["contact_links"])


def test_pr_template_sections() -> None:
    text = (ROOT / ".github" / "pull_request_template.md").read_text()
    for needle in (
        "## Workflow stage and traceability",
        "Closes #",
        "OpenSpec change:",
        "## Validation and hands-on review",
        "## Observability and deploy impact",
        "## Risks and rollback",
        "## Checklist",
    ):
        assert needle in text, needle
