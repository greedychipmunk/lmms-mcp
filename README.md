# lmms-mcp

An MCP (Model Context Protocol) server that exposes [LMMS](https://github.com/LMMS/lmms) music creation features to AI clients over stdio.

## Features

- **Project Creation**: Create minimal or renderable LMMS projects with instruments and patterns
- **Project Inspection**: Parse and query detailed project information, tracks, patterns, and notes
- **Project Editing**: Modify existing projects (tempo, volume, time signature, add/remove tracks, add notes)
- **Audio Rendering**: Render projects to WAV files using LMMS CLI
- **Instrument Catalog**: Browse available instruments, drum kits, and audio samples

## Quick Start

```bash
# Setup
~/.local/bin/uv venv .venv
~/.local/bin/uv pip install --python .venv/bin/python mcp

# Run all tests
./run_tests.sh

# Run the server
.venv/bin/python -m lmms_mcp.server

# Try the example
.venv/bin/python examples/create_beat.py
```

## MCP Client Configuration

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

## Available Tools (13 total)

### Project Creation
- `create_project` - Create minimal valid LMPS project
- `create_renderable_project` - Create project with notes for rendering

### Project Information
- `project_info` - Get project metadata and track info
- `project_tracks` - Query tracks with instruments and patterns
- `project_patterns` - Extract pattern and note details

### Project Editing
- `edit_project` - Batch operations (BPM, volume, tracks, notes)

### Rendering
- `render_to_audio` - Render to WAV via LMMS CLI
- `check_render_capability` - Check if rendering is available

### Instruments & Samples
- `list_available_instruments` - Browse all instruments
- `get_instrument_info` - Get instrument parameters
- `list_drum_kits` - Browse drum kits (TR-808, TR-909, CR-78)
- `list_audio_samples` - Browse sample library
- `get_drum_sample` - Locate specific drum samples

## Documentation

- **[ARCHITECTURE.md](ARCHITECTURE.md)** - Complete API reference, data structures, and LMMS XML format
- **[AGENTS.md](AGENTS.md)** - Development notes and verified facts
- **[examples/create_beat.py](examples/create_beat.py)** - Full workflow example

## Testing

```bash
# Run all tests
./run_tests.sh

# Individual tests
.venv/bin/python test/smoke.py          # All 13 tools
.venv/bin/python test/integration.py    # Create → edit → render
.venv/bin/python test/instruments.py    # Instrument catalog
```

## Environment Requirements

- Python 3.12+
- LMMS 1.2.2+ (optional, for rendering)
- The `mcp` package (2.x)

### LMMS Setup

LMMS should be installed at one of these locations:
- `/usr/bin/lmms`
- `/usr/local/bin/lmms`
- Available in PATH

## Example Workflow

```python
# Create a project with drums and bass
result = create_project(
    path="/tmp/mybeat.mmp",
    bpm=120,
    tracks=[
        {
            "name": "Kick",
            "instrument": "audiofileprocessor",
            "instrument_params": {"src": "drumsynth/tr808/Kick.ds"},
            "patterns": [{
                "name": "Beat",
                "pos": 0,
                "notes": [
                    {"key": 36, "vol": 120, "pos": 0, "len": 6},
                    {"key": 36, "vol": 100, "pos": 48, "len": 6}
                ]
            }]
        }
    ]
)

# Render to audio
render_to_audio(
    project_path="/tmp/mybeat.mmp",
    output_path="/tmp/mybeat.wav"
)
```

See [examples/create_beat.py](examples/create_beat.py) for a complete example.

## Performance

- Project creation: <100ms
- Project parsing: <50ms
- Rendering: ~5 seconds for 4-bar beat
- Server startup: <500ms

## Architecture

```
lmms_mcp/
├── server.py       # MCP server with 13 tools
├── parser.py       # Parse LMMS XML → Python dataclasses
├── builder.py      # Generate LMMS XML from Python
├── editor.py       # Modify existing projects
├── renderer.py     # Wrap LMMS CLI
└── instruments.py  # Instrument/sample catalog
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
- [x] Instrument and sample catalog
- [ ] Sample track support
- [ ] Beat/bassline pattern editing
- [ ] FX chain manipulation
- [ ] Automation track editing
- [ ] MIDI file import/export
- [ ] Preset management
- [ ] Batch rendering
