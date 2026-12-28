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

## Quick start

```bash
git clone https://github.com/greedychipmunk/lmms-mcp.git
cd lmms-mcp
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

Run the server manually:

```bash
.venv/bin/python -m lmms_mcp.server
# or, after an editable install:
lmms-mcp
```

## MCP client configuration

```json
{
  "mcpServers": {
    "lmms": {
      "command": "/absolute/path/to/lmms-mcp/.venv/bin/python",
      "args": ["-m", "lmms_mcp.server"]
    }
  }
}
```

After an editable install you can use the `lmms-mcp` entry point directly as the command.

## Example

```python
# Create a four-on-the-floor kick pattern and render it
create_project(
    path="/tmp/mybeat.mmp",
    bpm=120,
    tracks=[{
        "name": "Kick",
        "instrument": "audiofileprocessor",
        "instrument_params": {"src": "drumsynth/tr808/Kick.ds"},
        "patterns": [{
            "name": "Beat",
            "pos": 0,
            "notes": [{"key": 36, "vol": 120, "pos": i * 48, "len": 6} for i in range(4)]
        }]
    }]
)
render_to_audio(project_path="/tmp/mybeat.mmp", output_path="/tmp/mybeat.wav")
```

A complete, runnable workflow (drums + bass, create → inspect → render) lives in [`examples/create_beat.py`](examples/create_beat.py).

## Requirements

- Python 3.12+
- [LMMS](https://lmms.io) 1.2+ — optional; only needed for rendering and the bundled sample/drum-kit catalog

LMMS is detected at `/usr/bin/lmms`, `/usr/local/bin/lmms`, or anywhere on `PATH`. Use `check_render_capability` to verify.

## Development

```bash
./run_tests.sh   # smoke, catalog, integration, and example tests
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for the full API reference and LMMS XML structure notes, and [AGENTS.md](AGENTS.md) for contributor/agent guidance.

## Disclaimer

This project is not affiliated with or endorsed by the LMMS project. LMMS is a trademark of its respective owners.

## License

[MIT](LICENSE)
