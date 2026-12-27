# lmms-mcp

An MCP (Model Context Protocol) server that exposes LMMS project-file tools to AI clients over stdio.

Python 3.12 on the official `mcp` package (2.x — note: FastMCP was renamed to `MCPServer` in 2.x).

## Tools

| Tool | Description |
|------|-------------|
| `create_project` | Create a minimal valid LMMS `.mmp` project file (bpm, master volume, time signature, optional instrument tracks) |
| `project_info` | Parse a `.mmp` and report tempo, time signature, track count, and per-track name/type/instrument |

## Setup

```bash
~/.local/bin/uv venv .venv
~/.local/bin/uv pip install --python .venv/bin/python mcp
.venv/bin/python test/smoke.py   # stdio round trip: initialize, tools/list, create, inspect
```

System pip is externally managed (PEP 668) — always use the project venv.

## Run

```bash
.venv/bin/python server.py
```

## Use with an MCP client

The server speaks MCP over stdio (JSON-RPC). Point any MCP client at it:

```json
{ "mcpServers": { "lmms": { "command": "/home/user/Code/lmms-mcp/.venv/bin/python", "args": ["/home/user/Code/lmms-mcp/server.py"] } } }
```

## Environment notes

- LMMS 1.2.2 at `/usr/bin/lmms`; headless render: `lmms -r project.mmp -o out.wav`.
- Real reference XML: `/usr/share/lmms/projects/` (templates, demos, shorties).

## Roadmap

- `add_pattern` / `add_note` — a project renders only when a track has a pattern (`type="1"`) containing notes; that is the minimal renderable unit.
- `render_project` — wrap `lmms -r` and return the WAV path.
- Track/instrument editing on existing projects.
