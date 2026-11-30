"""Fail when a Markdown file links to a relative path that does not exist.

Only relative file links are checked. URLs, mail links and pure anchors are skipped, so the
check needs no network. Usage: check_md_links.py FILE...
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
FENCE = re.compile(r"^\s*(```|~~~)")
SKIP_PREFIXES = ("http://", "https://", "mailto:", "#", "<")


def broken_links(path: Path) -> list[str]:
    problems: list[str] = []
    in_fence = False
    for number, line in enumerate(path.read_text().splitlines(), start=1):
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for target in LINK.findall(line):
            if target.startswith(SKIP_PREFIXES):
                continue
            relative = unquote(target.split("#", 1)[0])
            if relative and not (path.parent / relative).exists():
                problems.append(f"{path}:{number}: broken link {target}")
    return problems


def main(argv: list[str]) -> int:
    problems = [p for name in argv for p in broken_links(Path(name))]
    for problem in problems:
        print(problem, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
