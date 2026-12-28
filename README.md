# lmms-mcp

[![CI](https://github.com/greedychipmunk/lmms-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/greedychipmunk/lmms-mcp/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![MCP](https://img.shields.io/badge/MCP-2.x-8A2BE2.svg)](https://modelcontextprotocol.io)
[![LMMS](https://img.shields.io/badge/LMMS-1.2%2B-orange.svg)](https://lmms.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

An MCP server that gives AI agents full control of [LMMS](https://github.com/LMMS/lmms) — create, inspect, edit, and render music projects over the Model Context Protocol (stdio transport).

## Features

- **Project creation** — build LMMS projects programmatically, with instrument tracks, patterns, and notes
- **Project inspection** — query metadata, tracks, patterns, and note-level detail
- **Project editing** — batch operations: tempo, volume, time signature, tracks, and notes
- **Audio rendering** — headless WAV rendering via the LMMS CLI (no GUI or audio device required)
- **Instrument & sample catalog** — browse built-in instruments, drum kits, and the bundled sample library

## Tools

| Category | Tool | Description |
|----------|------|-------------|
| Creation | `create_project` | Create a minimal valid LMMS `.mmp` project |
| Creation | `create_renderable_project` | Create a project with notes, ready to render |
| Inspection | `project_info` | Project metadata, tempo, and track summary |
| Inspection | `project_tracks` | All tracks with instruments and patterns |
| Inspection | `project_patterns` | Pattern and note-level detail |
| Editing | `edit_project` | Batch operations (BPM, volume, time signature, tracks, notes) |
| Rendering | `render_to_audio` | Render a project to WAV via the LMMS CLI |
| Rendering | `check_render_capability` | Check whether LMMS is available for rendering |
| Catalog | `list_available_instruments` | List built-in instruments |
| Catalog | `get_instrument_info` | Instrument parameters and metadata |
| Catalog | `list_drum_kits` | Available drum kits (TR-808, TR-909, CR-78) |
| Catalog | `list_audio_samples` | Browse the bundled sample library |
| Catalog | `get_drum_sample` | Locate a specific drum sample |

## Setup

### Just ask your agent

Any MCP-capable agent (Claude Code, Cursor, Letta Code, …) can install and configure this server for you. Paste this into your agent:

> Set up the lmms-mcp MCP server for me. If `uv` isn't installed yet, install it first (`curl -LsSf https://astral.sh/uv/install.sh | sh`). Then run `uv tool install lmms-mcp` and register the resulting `lmms-mcp` command as an MCP server (stdio, no args) in my client. Verify it works by listing the server's tools — there should be 13, including `create_project` — and then tell me what I can ask you to do next.

### Manual setup

Prefer to run it yourself? One command installs a global `lmms-mcp` executable from PyPI in an isolated environment — no clone, no venv, no pip:

```bash
uv tool install lmms-mcp
```

([uv](https://docs.astral.sh/uv/) is a fast Python package manager — install it with the curl command above, or with `pipx install uv`.)

Prefer no persistent install? MCP clients that support [`uvx`](https://docs.astral.sh/uv/#uvx) can launch the server on demand — see the client configuration below.

Working from a clone instead (handy for development)? `uv run` creates and syncs the environment on the fly — no manual venv step:

```bash
git clone https://github.com/greedychipmunk/lmms-mcp.git
cd lmms-mcp
uv run lmms-mcp
```

No `uv`? The classic fallback still works:

```bash
git clone https://github.com/greedychipmunk/lmms-mcp.git
cd lmms-mcp
python3.12 -m venv .venv
.venv/bin/pip install -e .
.venv/bin/lmms-mcp
```

## MCP client configuration

Using [`uvx`](https://docs.astral.sh/uv/#uvx)? Your client can launch the server on demand — no install step at all:

```json
{
  "mcpServers": {
    "lmms": {
      "command": "uvx",
      "args": ["lmms-mcp"]
    }
  }
}
```

Installed with `uv tool install`? Point your client at the global command:

```json
{
  "mcpServers": {
    "lmms": {
      "command": "lmms-mcp",
      "args": []
    }
  }
}
```

Running from a clone? Use `uv run --project`:

```json
{
  "mcpServers": {
    "lmms": {
      "command": "uv",
      "args": ["run", "--project", "/absolute/path/to/lmms-mcp", "lmms-mcp"]
    }
  }
}
```

This `mcpServers` format is what Claude Desktop, Cursor, Windsurf, and most other MCP clients read. If a GUI client can't find `uv` or `lmms-mcp` on its PATH, substitute the absolute path (`which uv`, `which lmms-mcp`).

## Example — just talk to it

```text
You:    Create an LMMS project called "chip-tune" at 140 BPM — kick on every
        beat, snare on 2 and 4, hi-hats on eighth notes.

Agent:  [create_project] Done — saved to /tmp/chip-tune.mmp with 3 tracks
        (Kick, Snare, Hats). Want me to add a bassline, or render it?

You:    Yes — a plucky bassline, then render it to WAV.

Agent:  [edit_project] [render_to_audio]
        Rendered /tmp/chip-tune.wav — 8.2 seconds, 1.4 MB.
```

Other things you can say:

| You say | Tool used |
|---------|-----------|
| "What drum kits ship with LMMS?" | `list_drum_kits` |
| "Show me the tracks and patterns in /tmp/chip-tune.mmp" | `project_tracks` |
| "What parameters does the SID instrument have?" | `get_instrument_info` |
| "Can this machine render audio headlessly?" | `check_render_capability` |

A scripted version of the workflow above lives in [`examples/create_beat.py`](examples/create_beat.py).

## Requirements

- Python 3.12+ — `uv` can download and manage it for you
- [uv](https://docs.astral.sh/uv/) — recommended; every setup path above uses it
- [LMMS](https://lmms.io) 1.2+ — optional; only needed for rendering and the bundled sample/drum-kit catalog

LMMS is detected at `/usr/bin/lmms`, `/usr/local/bin/lmms`, or anywhere on `PATH`. Use `check_render_capability` to verify.

## Development

```bash
./run_tests.sh   # smoke, catalog, integration, and example tests (uses uv when available)
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for the full API reference and LMMS XML structure notes, and [AGENTS.md](AGENTS.md) for contributor/agent guidance.

## Disclaimer

This project is not affiliated with or endorsed by the LMMS project. LMMS is a trademark of its respective owners.

## License

[MIT](LICENSE)