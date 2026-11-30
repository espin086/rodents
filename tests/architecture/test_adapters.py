"""Adapter rules as tests: adapters call the public API and hold no logic."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

import rodents

SRC = Path(__file__).resolve().parents[2] / "src" / "rodents"
PKG = "rodents"
ADAPTER_FILES = [
    SRC / "cli" / "main.py",
    SRC / "rest" / "app.py",
    SRC / "mcp_server" / "server.py",
    SRC / "tui" / "app.py",
]
PRESENT = [p for p in ADAPTER_FILES if p.exists()]


def _imported_names(path: Path) -> set[str]:
    """Return ``module.name`` for every from-import and ``module`` for plain imports."""
    names: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.update(f"{node.module}.{alias.name}" for alias in node.names)
            names.add(node.module)
    return names


@pytest.mark.parametrize("path", PRESENT, ids=lambda p: p.parent.name)
def test_adapters_import_the_package_root(path: Path) -> None:
    """Adapters reach logic through the package root, never through ``core`` directly."""
    names = _imported_names(path)
    assert any(n == PKG or (n.startswith(f"{PKG}.") and n.count(".") == 1) for n in names)
    assert not [n for n in names if n.startswith(f"{PKG}.core")], (
        f"{path.relative_to(SRC)} imports core directly; import from {PKG} instead"
    )


CORE = SRC / "core"
FORBIDDEN_ADAPTER_IMPORTS = {
    f"{PKG}.cli",
    f"{PKG}.rest",
    f"{PKG}.mcp_server",
    f"{PKG}.tui",
    "fastapi",
    "uvicorn",
    "mcp",
    "textual",
}
# Raise on purpose, with a reason in the commit. A failure is a prompt to move code into core.
MAX_STATEMENTS = 12
# Public callables that an adapter does not expose, with the reason.
ADAPTER_EXEMPTIONS: dict[str, str] = {
    "Config": "the settings as data: `configure` builds it, and `Status.config` carries it",
    "Status": "the answer every function returns; a surface shows it, none constructs it",
}


def _logic_violations(source: str, label: str) -> list[str]:
    """Name every function that has a loop, arithmetic, or too many statements."""
    found: list[str] = []
    for fn in ast.walk(ast.parse(source)):
        if not isinstance(fn, ast.FunctionDef | ast.AsyncFunctionDef):
            continue
        own: list[ast.AST] = []
        stack: list[ast.AST] = list(fn.body)
        while stack:
            node = stack.pop()
            own.append(node)
            if not isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.Lambda):
                stack.extend(ast.iter_child_nodes(node))
        statements = [n for n in own if isinstance(n, ast.stmt)]
        docstring = ast.get_docstring(fn) is not None
        count = len(statements) - int(docstring)
        if count > MAX_STATEMENTS:
            found.append(f"{label}:{fn.name} has {count} statements (limit {MAX_STATEMENTS})")
        banned = (
            ast.For,
            ast.AsyncFor,
            ast.While,
            ast.ListComp,
            ast.SetComp,
            ast.DictComp,
            ast.GeneratorExp,
            ast.BinOp,
            ast.AugAssign,
        )
        if any(isinstance(n, banned) for n in own):
            found.append(f"{label}:{fn.name} has a loop or arithmetic")
    return found


@pytest.mark.parametrize("path", sorted(CORE.rglob("*.py")), ids=lambda p: p.name)
def test_core_imports_no_adapter(path: Path) -> None:
    bad = {
        n
        for n in _imported_names(path)
        if n.split(".")[0] in {"fastapi", "uvicorn", "mcp", "textual"}
    } | {n for n in _imported_names(path) if n in FORBIDDEN_ADAPTER_IMPORTS}
    assert not bad, f"{path.relative_to(SRC)} imports an adapter: {sorted(bad)}"


@pytest.mark.parametrize("path", PRESENT, ids=lambda p: p.parent.name)
def test_adapter_functions_hold_no_logic(path: Path) -> None:
    assert not _logic_violations(path.read_text(), path.parent.name)


def test_the_logic_check_names_the_offender() -> None:
    loop = "def f(xs):\n    for x in xs:\n        print(x)\n"
    math = "def g(a, b):\n    return a + b\n"
    long = "def h():\n" + "    pass\n" * (MAX_STATEMENTS + 1)
    assert _logic_violations(loop, "x") == ["x:f has a loop or arithmetic"]
    assert _logic_violations(math, "x") == ["x:g has a loop or arithmetic"]
    assert "x:h has 13 statements" in _logic_violations(long, "x")[0]


def _referenced_names(path: Path) -> set[str]:
    return {n.id for n in ast.walk(ast.parse(path.read_text())) if isinstance(n, ast.Name)}


def test_every_public_callable_is_on_every_surface_or_exempt() -> None:
    callables = [
        n for n in rodents.__all__ if callable(getattr(rodents, n)) and n not in ADAPTER_EXEMPTIONS
    ]
    missing = [
        f"{n} is missing from {path.parent.name}"
        for n in callables
        for path in ADAPTER_FILES
        if n not in _referenced_names(path)
    ]
    assert not missing, missing
    assert all(ADAPTER_EXEMPTIONS.values()), "every exemption needs a reason"
