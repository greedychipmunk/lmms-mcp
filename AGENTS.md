# AGENTS.md — notes for agents working on lmms-mcp

## Verified facts (do not re-derive)

- The official Python `mcp` package is 2.x, where FastMCP was **renamed**: use `from mcp.server.mcpserver import MCPServer`. The v1 import `from mcp.server.fastmcp import FastMCP` raises ModuleNotFoundError.
- Working pattern (verified end-to-end on this box, mcp 2.4.1): `server = MCPServer(name="lmms-mcp", version="0.1.0")`; tools are `@server.tool()` decorated functions with type hints; `server.run()` defaults to stdio; a dict return value arrives at the client as `content[0].text` containing JSON.
- System pip is PEP 668 externally-managed — always use the project venv: `~/.local/bin/uv venv .venv` and `~/.local/bin/uv pip install --python .venv/bin/python mcp`.
- Minimal valid `.mmp`: `lmms-project` root (type="song" version="1.0") + `head` (bpm, mastervol, timesig) + `song`/`trackcontainer` + `fxmixer`. LMMS loads this but **refuses to render** ("project is empty").
- Minimal **renderable** project: an instrument track (`type="0"`) containing an `instrumenttrack` (with `<instrument name="..."/>`) plus a pattern (`type="1"`, len, steps, pos) containing at least one `note` (key, vol, len, pos). Verified: renders a WAV via `lmms -r`.
- Headless render: `lmms -r file.mmp -o out.wav` works on this server (no GUI/audio needed).
- Real reference XML: `/usr/share/lmms/projects/templates/Empty.mpt`, `/usr/share/lmms/projects/demos/*.mmp`.
- Smoke test: `.venv/bin/python test/smoke.py` drives the server over stdio and exercises both tools; keep it green in every commit.

## Working rules

- No sudo on this box. If a task needs root, report it instead of failing silently.
- Write files in small chunks (≤40 lines per Write call); extend with Edit. Never pad or repeat content.
- Prefer single-quoted strings in generated Python — nested double quotes in tool-call arguments are the top cause of malformed-JSON failures.
- Small commits with descriptive messages. Keep README and this file current.
