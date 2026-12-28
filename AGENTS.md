# AGENTS.md — notes for agents and contributors working on lmms-mcp

## Verified facts (do not re-derive)

- The official Python `mcp` package is 2.x, where FastMCP was **renamed**: use `from mcp.server.mcpserver import MCPServer`. The v1 import `from mcp.server.fastmcp import FastMCP` raises ModuleNotFoundError.
- Working pattern (verified with mcp 2.4.1): `server = MCPServer(name="lmms-mcp", version="0.2.0")`; tools are `@server.tool()`-decorated functions with type hints; `server.run()` defaults to stdio; a dict return value arrives at the client as `content[0].text` containing JSON.
- System pip may be PEP 668 externally-managed — use `uv` (`uv sync`, `uv run python ...`, `uv tool install .`); the repo ships a committed `uv.lock` and CI runs `uv sync --frozen`. Classic `python3.12 -m venv .venv` still works.
- Minimal valid `.mmp`: `lmms-project` root (type="song" version="1.0") + `head` (bpm, mastervol, timesig) + `song`/`trackcontainer` + `fxmixer`. LMMS loads this but **refuses to render** ("project is empty").
- Minimal **renderable** project: an instrument track (`type="0"`) containing an `instrumenttrack` (with `<instrument name="..."/>`) plus a pattern (`type="1"`, len, steps, pos) containing at least one `note` (key, vol, len, pos). Verified: renders a WAV via `lmms -r`.
- Headless render: `lmms -r file.mmp -o out.wav` works without a GUI or audio device.
- Real reference XML: `/usr/share/lmms/projects/templates/Empty.mpt`, `/usr/share/lmms/projects/demos/*.mmp`.
- Smoke test: `./run_tests.sh` drives the server over stdio and exercises all tools; keep it green in every commit.
- When adding a `@server.tool()` function, do not name it identically to an imported helper — the decorator binding shadows the import and causes infinite recursion. Alias imports (`from .instruments import list_drum_kits as _list_drum_kits`) if needed.

## Architecture

- **lmms_mcp/parser.py**: Parses LMMS XML into structured data (TrackInfo, Pattern, Note dataclasses)
- **lmms_mcp/builder.py**: Generates LMMS XML from Python structures
- **lmms_mcp/editor.py**: ProjectEditor class for modifying existing projects
- **lmms_mcp/renderer.py**: Wraps the LMMS CLI for audio rendering
- **lmms_mcp/instruments.py**: Instrument, drum-kit, and sample catalog
- **lmms_mcp/server.py**: MCP server with all `@server.tool()` decorated functions

## Testing

- **test/smoke.py**: Drives the server over stdio, exercises all tools
- **test/instruments.py**: Validates the instrument/sample catalog tools
- **test/integration.py**: Full workflow — create project, inspect, edit, render to WAV

## LMMS XML Structure

### Track types
- `0`: Instrument track (with instrumenttrack element)
- `1`: Beat/bassline track (with bbtrack sub-tracks)
- `2`: Sample track
- `5`: MIDI track
- `6`: Automation track

### Instrument track structure
```xml
<track type="0" name="Track name" muted="0" solo="0">
  <instrumenttrack pitch="0" vol="100" fxch="0" pan="0" basenote="57">
    <instrument name="tripleoscillator">
      <tripleoscillator ...params.../>
    </instrument>
    <eldata .../>
    <chordcreator .../>
    <arpeggiator .../>
    <midiport .../>
    <fxchain .../>
  </instrumenttrack>
  <pattern type="1" name="Pattern" pos="0" len="192" steps="16">
    <note key="60" vol="100" pos="0" len="12" pan="0"/>
  </pattern>
</track>
```

### Beat/bassline structure
```xml
<track type="1" name="Beat/Bassline">
  <bbtrack>
    <trackcontainer type="bbtrackcontainer">
      <track type="0" name="Kick">
        <instrumenttrack>
          <instrument name="audiofileprocessor">
            <audiofileprocessor src="drumsynth/tr808/Kick.ds"/>
          </instrument>
        </instrumenttrack>
        <pattern type="0" name="Kick" pos="0" len="192"/>
      </track>
    </trackcontainer>
    <bbtco usestyle="1" name="Beat/Bassline" pos="0" len="1536" color="4282417407"/>
  </bbtrack>
</track>
```

## Available Instruments

- `tripleoscillator`: 3-oscillator synthesizer (most flexible)
- `audiofileprocessor`: Sample playback (drums, one-shots)
- `OpulenZ`: FM synthesizer with presets
- `SID`: Commodore 64 sound chip emulation
- `ZynAddSubFX`: Advanced additive/subtractive synth

## Bundled Samples (LMMS install)

Located at `/usr/share/lmms/samples/`:
- `drumsynth/tr808/`: Roland TR-808 samples (Kick, Snare, Clave, …)
- `drumsynth/tr909/`: Roland TR-909 samples
- `drumsynth/cr78/`: Roland CR-78 samples
- `latin/`: Latin guitar and brass loops
- `instruments/`: Instrument loops (steel guitar, flute, bass)
- `stringsnpads/`: String and pad loops
- `shapes/`: Waveform shapes for oscillators
