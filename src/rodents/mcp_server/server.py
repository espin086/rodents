"""MCP adapter over the official SDK. One tool per public callable; no logic here."""

from __future__ import annotations

import functools
from collections.abc import Callable
from typing import Any

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from rodents import (
    DesktopError,
    __version__,
    configure,
    start,
    status,
    stop,
    telemetry,
    toggle,
)


def _bad_input_is_a_tool_error(fn: Callable[..., Any]) -> Callable[..., Any]:
    """Wrap a public callable so a refusal reaches the client as a tool error, not a crash."""

    @functools.wraps(fn)
    def tool(*args: Any, **kwargs: Any) -> Any:
        try:
            return fn(*args, **kwargs)
        except (ValueError, DesktopError) as exc:
            raise ToolError(str(exc)) from exc

    return tool


def _traced(fn: Callable[..., Any]) -> Callable[..., Any]:
    """Wrap a public callable in one ``mcp.<tool>`` span. Arguments are never attributes."""

    @functools.wraps(fn)
    def tool(*args: Any, **kwargs: Any) -> Any:
        with telemetry.span(f"mcp.{fn.__name__}", {"surface": "mcp", "mcp.tool": fn.__name__}):
            return fn(*args, **kwargs)

    return tool


def build_server() -> MCPServer:
    """Build the server. Nothing runs until the caller starts a transport."""
    server = MCPServer("rodents", version=__version__)
    telemetry.setup()
    server.add_tool(_bad_input_is_a_tool_error(_traced(configure)))
    server.add_tool(_bad_input_is_a_tool_error(_traced(start)))
    server.add_tool(_bad_input_is_a_tool_error(_traced(stop)))
    server.add_tool(_bad_input_is_a_tool_error(_traced(toggle)))
    server.add_tool(_bad_input_is_a_tool_error(_traced(status)))
    return server
