# MCP server

The `mcp` extra exposes the public Python API to any MCP client over stdio. One tool per
public function, named after it; the description is its docstring. The tools are `configure`,
`start`, `stop`, `toggle` and `status`. Remote transports and auth are out of scope.

Why use it: an agent can start and stop the jiggler with the same functions the terminal UI
calls, and a bad setting or a machine without a desktop comes back as a tool error instead of
a crash. The server moves the pointer of the machine it runs on, and the movement stops when
the server process ends.

## Run it

```bash
uvx --from "rodents[mcp] @ git+https://github.com/espin086/rodents" rodents mcp
```

The server speaks JSON-RPC on stdout, so nothing else is written there. Logs go to stderr.
Without the extra the command exits 3 and prints the install lines for uv and pip.

## Claude Code

```bash
claude mcp add rodents -- uvx --from "rodents[mcp] @ git+https://github.com/espin086/rodents" rodents mcp
```

Or in `.mcp.json`:

```json
{
  "mcpServers": {
    "rodents": {
      "command": "uvx",
      "args": ["--from", "rodents[mcp] @ git+https://github.com/espin086/rodents", "rodents", "mcp"]
    }
  }
}
```

## Codex

In `~/.codex/config.toml`:

```toml
[mcp_servers.rodents]
command = "uvx"
args = ["--from", "rodents[mcp] @ git+https://github.com/espin086/rodents", "rodents", "mcp"]
```

## Check it

```bash
claude mcp list
```

The server should show as connected and list the five tools.
