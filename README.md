# lmms-mcp

An MCP (Model Context Protocol) server that exposes LMMS project-file tools to AI clients over stdio.

## Tools

| Tool | Description |
|------|-------------|
| `create_project` | Create a minimal valid LMMS `.mmp` project file (bpm, master volume, time signature, optional instrument tracks) |
| `project_info` | Parse a `.mmp` and report tempo, time signature, track count, and per-track name/type/instrument |

## Setup

```bash
npm install
npm run smoke   # stdio round trip: initialize, tools/list, create, inspect
```

## Use with an MCP client

The server speaks MCP over stdio (JSON-RPC). Point any MCP client at it:

```json
{ "mcpServers": { "lmms": { "command": "node", "args": ["/home/user/Code/lmms-mcp/src/index.js"] } } }
```

## Environment notes

- Node.js 22, ESM only (`"type": "module"` — the MCP SDK has no CommonJS entry).
- LMMS 1.2.2 at `/usr/bin/lmms`; headless render: `lmms -r project.mmp -o out.wav`.
- Real reference projects: `/usr/share/lmms/projects/` (templates, demos, shorties).

## Roadmap

- `add_pattern` / `add_note` — a project renders only when a track has a pattern (`type="1"`) containing notes; that is the minimal renderable unit.
- `render_project` — wrap `lmms -r` and return the WAV path.
- Track/instrument editing on existing projects.
