"""Render a Homebrew formula for a released package (design 0005 D5, option B).

The formula builds a virtualenv in ``libexec``, installs hash-pinned wheels from a
requirements file exported from ``uv.lock``, then installs the project's own sdist.
``render`` is a pure function; ``main`` only gathers inputs and prints.

    uv export --locked --no-dev --no-emit-project --all-extras --no-header \
        --format requirements-txt > requirements.txt
    python scripts/brew_formula.py --version 1.2.3 --sdist-url URL --sha256 HEX \
        --requirements requirements.txt > Formula/rodents.rb
"""

from __future__ import annotations

import argparse
import re
import sys
import tomllib
from pathlib import Path

PYTHON = "python@3.12"

TEMPLATE = """class {klass} < Formula
  desc {desc}
  homepage {homepage}
  url {url}
  sha256 {sha256}
  license {license}

  depends_on "{python}"

  def install
    venv = libexec/"venv"
    system "{python_bin}", "-m", "venv", venv
    (buildpath/"requirements.txt").write <<~'REQ'
{requirements}
    REQ
    system venv/"bin/python", "-m", "pip", "install", "--require-hashes", "--no-deps",
           "-r", buildpath/"requirements.txt"
    system venv/"bin/python", "-m", "pip", "install", "--no-deps", buildpath
    bin.install_symlink venv/"bin/{cli}"
  end

  test do
    assert_match version.to_s, shell_output("#{{bin}}/{cli} --version")
  end
end
"""


def class_name(distribution: str) -> str:
    """CamelCase class name Homebrew expects: ``rodents`` -> ``Rodents``."""
    return "".join(part.capitalize() for part in re.split(r"[-_.]+", distribution) if part)


def _logical_requirements(text: str) -> list[str]:
    """Join backslash continuations, drop comments and blanks."""
    joined = re.sub(r"\s*\\\s*\n\s*", " ", text)
    lines = (line.strip() for line in joined.splitlines())
    return [line for line in lines if line and not line.startswith("#")]


def _quote(value: str) -> str:
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def render(
    *,
    name: str,
    description: str,
    homepage: str,
    license_id: str,
    cli: str,
    sdist_url: str,
    sha256: str,
    requirements: str,
) -> str:
    """Return the formula text. Raises ``ValueError`` on a requirement without a hash."""
    pins = _logical_requirements(requirements)
    unhashed = [p for p in pins if "--hash=sha256:" not in p]
    if unhashed:
        raise ValueError(f"requirement without a hash: {unhashed[0]}")
    body = "\n".join(f"      {pin}" for pin in pins)
    return TEMPLATE.format(
        klass=class_name(name),
        desc=_quote(description),
        homepage=_quote(homepage),
        url=_quote(sdist_url),
        sha256=_quote(sha256),
        license=_quote(license_id),
        python=PYTHON,
        python_bin=PYTHON.replace("@", ""),
        requirements=body,
        cli=cli,
    )


def main(argv: list[str], root: Path) -> int:
    """Read ``pyproject.toml`` under ``root`` and the CLI flags, print the formula."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdist-url", required=True)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--requirements", required=True, type=Path)
    args = parser.parse_args(argv)
    project = tomllib.loads((root / "pyproject.toml").read_text())["project"]
    (cli,) = project["scripts"]
    sys.stdout.write(
        render(
            name=project["name"],
            description=project["description"],
            homepage=project["urls"]["Homepage"],
            license_id=project["license"],
            cli=cli,
            sdist_url=args.sdist_url,
            sha256=args.sha256,
            requirements=args.requirements.read_text(),
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:], Path(__file__).resolve().parents[1]))
