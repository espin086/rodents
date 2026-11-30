"""Turn a Cobertura ``coverage.xml`` into a Shields endpoint JSON for the README badge.

    python scripts/coverage_badge.py coverage.xml > coverage.json

The percentage is rounded down, so the badge never shows more than was measured.
"""

from __future__ import annotations

import json
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

# (minimum percent, Shields color), highest first.
COLORS = [(90, "brightgreen"), (80, "green"), (70, "yellowgreen"), (60, "yellow"), (50, "orange")]


def percentage(xml_path: Path) -> int:
    root = ET.parse(xml_path).getroot()  # noqa: S314
    covered = int(root.get("lines-covered", 0)) + int(root.get("branches-covered", 0))
    valid = int(root.get("lines-valid", 0)) + int(root.get("branches-valid", 0))
    if valid == 0:
        raise ValueError(f"{xml_path} has no measurable lines")
    return math.floor(100 * covered / valid)


def color(percent: int) -> str:
    return next((name for floor, name in COLORS if percent >= floor), "red")


def endpoint(percent: int) -> dict[str, object]:
    return {
        "schemaVersion": 1,
        "label": "coverage",
        "message": f"{percent}%",
        "color": color(percent),
    }


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    print(json.dumps(endpoint(percentage(Path(argv[0])))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
