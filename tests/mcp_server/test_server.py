"""MCP adapter tests over the SDK's in-process client. No network, no subprocess."""

from __future__ import annotations

import inspect
import json

import anyio
from mcp import Client
from mcp_types import TextContent

import rodents
from rodents import DesktopError, service, status
from rodents.engine import Jiggler
from rodents.mcp_server.server import build_server

# Data and error types, not operations: a tool returns or raises them.
EXEMPT: set[str] = {"Config", "Status", "DesktopError"}


def _public_callables() -> dict[str, object]:
    named = {n: getattr(rodents, n) for n in rodents.__all__}
    return {n: o for n, o in named.items() if callable(o) and n not in EXEMPT}


def _run(coro_fn):  # type: ignore[no-untyped-def]
    return anyio.run(coro_fn)


def test_tools_mirror_public_api() -> None:
    async def go() -> list[tuple[str, str | None]]:
        async with Client(build_server()) as client:
            listed = await client.list_tools()
            return [(t.name, t.description) for t in listed.tools]

    tools = dict(_run(go))
    expected = _public_callables()
    assert set(tools) == set(expected)
    for name, fn in expected.items():
        assert (tools[name] or "").strip() == inspect.getdoc(fn)


def _call(client: Client, name: str, arguments: dict[str, object] | None = None):  # type: ignore[no-untyped-def]
    return client.call_tool(name, arguments or {})


def test_tools_drive_the_same_jiggler() -> None:
    """Scenario: Every surface drives the same jiggler."""

    async def go() -> list[str]:
        async with Client(build_server()) as client:
            states = []
            applied = await _call(client, "configure", {"delay_mean": 30, "switch_tabs": False})
            assert not applied.is_error
            for tool in ("start", "toggle", "toggle", "stop", "status"):
                result = await _call(client, tool)
                assert not result.is_error
                block = result.content[0]
                assert isinstance(block, TextContent)
                states.append(json.loads(block.text)["state"])
            return states

    assert _run(go) == ["active", "stopped", "active", "stopped", "stopped"]
    assert status().config.delay_mean == 30.0
    assert status().config.switch_tabs is False


def test_bad_setting_is_a_tool_error() -> None:
    async def go() -> tuple[bool, str, bool]:
        async with Client(build_server()) as client:
            bad = await _call(client, "configure", {"start_time": "9am"})
            block = bad.content[0]
            assert isinstance(block, TextContent)
            good = await _call(client, "status")  # server kept running
            return bad.is_error, block.text, good.is_error

    is_error, text, still_ok = _run(go)
    assert is_error
    assert "start time must be HH:MM" in text
    assert not still_ok


def test_no_desktop_is_a_tool_error() -> None:
    """Scenario: A machine without a desktop refuses to start."""

    def no_display() -> None:
        raise DesktopError("cannot control this desktop")

    service.install(Jiggler(desktop_factory=no_display))  # type: ignore[arg-type]

    async def go() -> tuple[bool, str]:
        async with Client(build_server()) as client:
            bad = await _call(client, "start")
            block = bad.content[0]
            assert isinstance(block, TextContent)
            return bad.is_error, block.text

    is_error, text = _run(go)
    assert is_error
    assert "cannot control this desktop" in text
