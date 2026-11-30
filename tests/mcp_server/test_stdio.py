"""Run ``<cli> mcp`` as a real subprocess and speak JSON-RPC over its stdio."""

from __future__ import annotations

import json
import subprocess
import sys

INIT = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2025-06-18",
        "capabilities": {},
        "clientInfo": {"name": "test", "version": "0"},
    },
}


def _session() -> tuple[list[str], str]:
    lines = [
        json.dumps(INIT),
        json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}),
    ]
    lines.append(json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}))
    proc = subprocess.run(
        [sys.executable, "-m", "rodents.cli.main", "mcp"],
        input="\n".join(lines) + "\n",
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    return proc.stdout.splitlines(), proc.stderr


def test_initialize_handshake_over_stdio() -> None:
    out, _ = _session()
    first = json.loads(out[0])
    assert first["jsonrpc"] == "2.0"
    assert first["id"] == 1
    assert first["result"]["serverInfo"]["name"] == "rodents"


def test_stdout_carries_only_protocol_messages() -> None:
    out, _ = _session()
    assert out
    for line in out:
        assert json.loads(line)["jsonrpc"] == "2.0"
