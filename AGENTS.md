# AGENTS.md — notes for agents working on lmms-mcp

## Verified facts (do not re-derive)

- The official Python `mcp` package is 2.x, where FastMCP was **renamed**: use `from mcp.server.mcpserver import MCPServer`. The v1 import `from mcp.server.fastmcp import FastMCP` raises ModuleNotFoundError.
- Working pattern (verified end-to-end on this box, mcp 2.4.1): `server = MCPServer(name="lmms-mcp", version="0.2.0")`; tools are `@server.tool()` decorated functions with type hints; `server.run()` defaults to stdio; a dict return value arrives at the client as `content[0].text` containing JSON.
- System pip is PEP 668 externally-managed — always use the project venv: `~/.local/bin/uv venv .venv` and `~/.local/bin/uv pip install --python .venv/bin/python mcp`.
- Minimal valid `.mmp`: `lmms-project` root (type="song" version="1.0") + `head` (bpm, mastervol, timesig) + `song`/`trackcontainer` + `fxmixer`. LMMS loads this but **refuses to render** ("project is empty").
- Minimal **renderable** project: an instrument track (`type="0"`) containing an `instrumenttrack` (with `<instrument name="..."/>`) plus a pattern (`type="1"`, len, steps, pos) containing at least one `note` (key, vol, len, pos). Verified: renders a WAV via `lmms -r`.
- Headless render: `lmms -r file.mmp -o out.wav` works on this server (no GUI/audio needed).
- Real reference XML: `/usr/share/lmms/projects/templates/Empty.mpt`, `/usr/share/lmms/projects/demos/*.mmp`.
- Smoke test: `.venv/bin/python test/smoke.py` drives the server over stdio and exercises all tools; keep it green in every commit.

## Working rules

- No sudo on this box. If a task needs root, report it instead of failing silently.
- Write files in small chunks (≤40 lines per Write call); extend with Edit. Never pad or repeat content.
- Prefer single-quoted strings in generated Python — nested double quotes in tool-call arguments are the top cause of malformed-JSON failures.
- Small commits with descriptive messages. Keep README and this file current.

## Architecture

- **lmms_mcp/parser.py**: Parses LMMS XML into structured data (TrackInfo, Pattern, Note dataclasses)
- **lmms_mcp/builder.py**: Generates LMMS XML from Python structures
- **lmms_mcp/editor.py**: ProjectEditor class for modifying existing projects
- **lmms_mcp/renderer.py**: Wraps LMMS CLI for audio rendering
- **lmms_mcp/server.py**: MCP server with all @server.tool() decorated functions

## Testing

- **test/smoke.py**: Drives server over stdio, exercises all 8 tools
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

## Available Drum Samples

Located at `/usr/share/lmms/samples/drumsynth/`:
- `tr808/`: Roland TR-808 samples (Kick, Snare, Clave, etc.)
- `tr909/`: Roland TR-909 samples
- `cr78/`: Roland CR-78 samples
- `latin/`: Latin percussion
- `acoustic/`: Acoustic drum samples

## Available Audio Samples

Located at `/usr/share/lmms/samples/`:
- `drumsynth/`: Drum machine samples (.ds files)
- `latin/`: Latin guitar and brass loops
- `instruments/`: Instrument loops (steel guitar, flute, bass)
- `stringsnpads/`: String and pad loops
- `shapes/`: Waveform shapes for oscillators
