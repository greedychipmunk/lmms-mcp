# lmms-mcp

An MCP (Model Context Protocol) server that exposes [LMMS](https://github.com/LMMS/lmms) music creation features to AI clients over stdio.

## Features

- **Project Creation**: Create minimal or renderable LMMS projects with instruments and patterns
- **Project Inspection**: Parse and query detailed project information, tracks, patterns, and notes
- **Project Editing**: Modify existing projects (tempo, volume, time signature, add/remove tracks, add notes)
- **Audio Rendering**: Render projects to WAV files using LMMS CLI

## Installation

```bash
# Create virtual environment
~/.local/bin/uv venv .venv

# Install dependencies
~/.local/bin/uv pip install --python .venv/bin/python mcp

# Run smoke test
.venv/bin/python test/smoke.py

# Run integration test
.venv/bin/python test/integration.py
```

## Usage

### Running the Server

```bash
.venv/bin/python -m lmms_mcp.server
```

### MCP Client Configuration

```json
{
  "mcpServers": {
    "lmms": {
      "command": "/path/to/lmms-mcp/.venv/bin/python",
      "args": ["/path/to/lmms-mcp", "-m", "lmms_mcp.server"]
    }
  }
}
```

## Available Tools

### Project Creation

- **create_project**: Create a minimal valid LMMS .mmp project file
- **create_renderable_project**: Create a project with notes that can be rendered to audio

### Project Information

- **project_info**: Get detailed project metadata, tempo, and track information
- **project_tracks**: Query all tracks with instrument and pattern details
- **project_patterns**: Extract pattern and note information

### Project Editing

- **edit_project**: Apply multiple edit operations (set BPM, volume, time signature, add/remove tracks, add notes)

### Rendering

- **render_to_audio**: Render project to WAV using LMMS CLI
- **check_render_capability**: Check if LMMS is available for rendering

## Environment Requirements

- Python 3.12+
- LMMS 1.2.2+ (optional, for rendering)
- The `mcp` package (2.x)

### LMMS Setup

LMMS should be installed at one of these locations:
- `/usr/bin/lmms`
- `/usr/local/bin/lmms`
- Available in PATH

The server will automatically detect LMMS for rendering.

## Architecture

- **parser.py**: Parses LMMS XML project files into structured Python data
- **builder.py**: Generates valid LMMS XML from Python structures
- **editor.py**: Loads, modifies, and saves existing projects
- **renderer.py**: Wraps LMMS CLI for audio rendering
- **server.py**: MCP server exposing all tools

## Testing

```bash
# Smoke test - exercises all tools
.venv/bin/python test/smoke.py

# Integration test - full workflow: create, edit, render
.venv/bin/python test/integration.py
```

## Development

The project uses the official MCP Python package (2.x) with `MCPServer`:

```python
from mcp.server.mcpserver import MCPServer

server = MCPServer(name="lmms-mcp", version="0.2.0")

@server.tool()
def my_tool(param: str) -> dict:
    """Tool description."""
    return {"result": param}
```

## References

- LMMS Project Files: `/usr/share/lmms/projects/` (templates, demos, tutorials)
- LMMS Documentation: https://lmms.io/documentation/
- MCP Protocol: https://modelcontextprotocol.io/

## License

MIT

## Roadmap

- [x] Project creation with instruments and patterns
- [x] Project inspection (tracks, patterns, notes)
- [x] Project editing (BPM, volume, tracks, notes)
- [x] Audio rendering via LMMS CLI
- [ ] Sample track support
- [ ] Beat/bassline pattern editing
- [ ] FX chain manipulation
- [ ] Automation track editing
- [ ] MIDI file import/export
