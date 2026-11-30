"""scripts/check_md_links.py flags relative links to files that do not exist."""

from __future__ import annotations

import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_md_links.py"
spec = importlib.util.spec_from_file_location("check_md_links", SCRIPT)
assert spec and spec.loader
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def test_broken_relative_link_is_reported(tmp_path: Path) -> None:
    (tmp_path / "real.md").write_text("x")
    doc = tmp_path / "a.md"
    doc.write_text(
        "[ok](real.md) [anchor](#top) [web](https://example.com/x) [file](real.md#h)\n"
        "```\n[in fence](missing.md)\n```\n"
        "[gone](missing.md)\n"
    )
    assert mod.broken_links(doc) == [f"{doc}:5: broken link missing.md"]
