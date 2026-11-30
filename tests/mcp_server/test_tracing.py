"""One span per MCP tool call."""

from __future__ import annotations

import anyio
from mcp import Client

from rodents.mcp_server.server import build_server


def _call(start_time: str) -> bool:
    async def go() -> bool:
        async with Client(build_server()) as client:
            return (await client.call_tool("configure", {"start_time": start_time})).is_error

    return anyio.run(go)


def test_tool_call_emits_one_span(spans: object) -> None:
    assert _call("09:00") is False
    (done,) = spans.get_finished_spans()  # type: ignore[attr-defined]
    assert done.name == "mcp.configure"
    assert dict(done.attributes or {}) == {"surface": "mcp", "mcp.tool": "configure"}


def test_failed_tool_call_is_an_error_span(spans: object) -> None:
    assert _call("9am") is True
    (done,) = spans.get_finished_spans()  # type: ignore[attr-defined]
    assert done.status.status_code.name == "ERROR"
    assert [e.name for e in done.events] == ["exception"]
