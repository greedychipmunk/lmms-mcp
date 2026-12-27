# LMMS MCP Server - Architecture & API Reference

## Overview

The LMMS MCP server exposes LMMS music production capabilities through the Model Context Protocol (MCP). It provides 13 tools for creating, inspecting, editing, and rendering LMMS projects.

## Architecture

### Core Modules

```
lmms_mcp/
├── __init__.py          # Package initialization
├── server.py            # MCP server with 13 tools
├── parser.py            # Parse LMMS XML → Python dataclasses
├── builder.py           # Generate LMMS XML from Python structures
├── editor.py            # Modify existing projects
├── renderer.py          # Wrap LMMS CLI for audio rendering
└── instruments.py       # Instrument and sample catalog
```

### Data Flow

1. **MCP Client** → sends JSON-RPC requests over stdio
2. **Server** (`server.py`) → routes to tool functions
3. **Tools** → use parser/builder/editor/renderer modules
4. **LMMS CLI** → renders projects to WAV (optional)

## MCP Tools Reference

### Project Creation

#### `create_project(path, bpm, mastervol, masterpitch, timesig, tracks)`
Create a minimal valid LMMS .mmp project file.

**Parameters:**
- `path` (str): Output file path
- `bpm` (int): Tempo (default: 140)
- `mastervol` (int): Master volume 0-200 (default: 100)
- `masterpitch` (int): Pitch in cents (default: 0)
- `timesig` (list[int]): [numerator, denominator] (default: [4, 4])
- `tracks` (list[dict]): Track definitions

**Track Definition:**
```python
{
    "name": "Track Name",
    "type": 0,  # 0=instrument, 1=beat/bassline, 6=automation
    "instrument": "tripleoscillator",
    "instrument_params": {...},  # Optional
    "patterns": [
        {
            "name": "Pattern 1",
            "pos": 0,
            "length": 192,
            "steps": 16,
            "notes": [
                {"key": 60, "vol": 100, "pos": 0, "len": 12}
            ]
        }
    ]
}
```

**Returns:**
```python
{
    "path": "/path/to/project.mmp",
    "bpm": 140,
    "mastervol": 100,
    "timesig": (4, 4),
    "trackCount": 1
}
```

#### `create_renderable_project(path, bpm)`
Create a project with notes that can be rendered to audio.

**Parameters:**
- `path` (str): Output file path
- `bpm` (int): Tempo (default: 140)

**Returns:**
```python
{
    "path": "/path/to/project.mmp",
    "bpm": 140,
    "trackCount": 1,
    "noteCount": 4
}
```

### Project Information

#### `project_info(path)`
Get detailed project metadata, tempo, and track information.

**Parameters:**
- `path` (str): Path to .mmp file

**Returns:**
```python
{
    "path": "/path/to/project.mmp",
    "type": "song",
    "version": "1.0",
    "creator": "lmms-mcp",
    "bpm": 140,
    "mastervol": 100,
    "masterpitch": 0,
    "timesig": "4/4",
    "trackCount": 2,
    "tracks": [...],
    "timeline": {"loop_start": 0, "loop_end": 192}
}
```

#### `project_tracks(path)`
Query all tracks with instrument and pattern details.

**Parameters:**
- `path` (str): Path to .mmp file

**Returns:**
```python
{
    "path": "/path/to/project.mmp",
    "trackCount": 2,
    "tracks": [
        {
            "index": 0,
            "name": "Lead",
            "type": "instrument",
            "muted": False,
            "solo": False,
            "volume": 100,
            "pan": 0,
            "instrument": "tripleoscillator",
            "patterns": [...]
        }
    ]
}
```

#### `project_patterns(path, track_index=None)`
Extract pattern and note information.

**Parameters:**
- `path` (str): Path to .mmp file
- `track_index` (int, optional): Filter to specific track

**Returns:**
```python
{
    "path": "/path/to/project.mmp",
    "patternCount": 3,
    "patterns": [
        {
            "trackIndex": 0,
            "trackName": "Lead",
            "patternName": "Pattern 1",
            "position": 0,
            "length": 192,
            "steps": 16,
            "notes": [
                {"key": 60, "velocity": 100, "position": 0, "length": 12}
            ]
        }
    ]
}
```

### Project Editing

#### `edit_project(path, operations)`
Apply multiple edit operations to a project.

**Parameters:**
- `path` (str): Path to .mmp file
- `operations` (list[dict]): List of edit operations

**Supported Operations:**
```python
# Set tempo
{"op": "set_bpm", "bpm": 120}

# Set master volume
{"op": "set_master_volume", "volume": 80}

# Set time signature
{"op": "set_time_signature", "numerator": 3, "denominator": 4}

# Add track
{"op": "add_track", "name": "Bass", "type": 0, "instrument": "tripleoscillator"}

# Remove track
{"op": "remove_track", "index": 0}

# Toggle mute
{"op": "toggle_mute", "index": 0}

# Toggle solo
{"op": "toggle_solo", "index": 0}

# Add note
{"op": "add_note", "track_index": 0, "pattern_pos": 0, "key": 60, "vol": 100}
```

**Returns:**
```python
{
    "path": "/path/to/project.mmp",
    "operations": [
        {"op": "set_bpm", "success": True},
        {"op": "add_track", "success": True, "index": 1}
    ],
    "trackCount": 2
}
```

### Rendering

#### `render_to_audio(project_path, output_path=None)`
Render project to WAV using LMMS CLI.

**Parameters:**
- `project_path` (str): Path to .mmp file
- `output_path` (str, optional): Output WAV path (default: .wav extension)

**Returns:**
```python
{
    "success": True,
    "output_path": "/path/to/output.wav",
    "stdout": "...",
    "stderr": "..."
}
```

#### `check_render_capability()`
Check if LMMS is available for rendering.

**Returns:**
```python
{
    "available": True,
    "lmms_path": "/usr/bin/lmms",
    "message": "LMMS found. Rendering is available."
}
```

### Instruments & Samples

#### `list_available_instruments()`
List all available LMMS instruments.

**Returns:**
```python
{
    "count": 5,
    "instruments": [
        {
            "name": "tripleoscillator",
            "display_name": "Triple Oscillator",
            "category": "synthesizer",
            "description": "3-oscillator synthesizer..."
        }
    ]
}
```

#### `get_instrument_info(name)`
Get detailed information about a specific instrument.

**Parameters:**
- `name` (str): Instrument name

**Returns:**
```python
{
    "found": True,
    "name": "tripleoscillator",
    "display_name": "Triple Oscillator",
    "category": "synthesizer",
    "description": "...",
    "params": {...}
}
```

#### `list_drum_kits()`
List available drum kits and their samples.

**Returns:**
```python
{
    "count": 3,
    "drum_kits": [
        {
            "name": "tr808",
            "display_name": "Roland TR-808",
            "path": "/usr/share/lmms/samples/drumsynth/tr808",
            "samples": ["Kick", "Snare", "Clave", ...]
        }
    ]
}
```

#### `list_audio_samples(category=None)`
List available audio samples.

**Parameters:**
- `category` (str, optional): Filter by category

**Returns:**
```python
{
    "count": 10,
    "category": "latin",
    "samples": [
        {
            "name": "latin_guitar01",
            "path": "/usr/share/lmms/samples/latin/latin_guitar01.ogg",
            "category": "latin",
            "format": "ogg"
        }
    ]
}
```

#### `get_drum_sample(kit_name, sample_name)`
Get the path to a specific drum sample.

**Parameters:**
- `kit_name` (str): Drum kit name (e.g., 'tr808')
- `sample_name` (str): Sample name (e.g., 'Kick')

**Returns:**
```python
{
    "found": True,
    "kit": "tr808",
    "sample": "Kick",
    "path": "/usr/share/lmms/samples/drumsynth/tr808/Kick.ds"
}
```

## LMMS XML Structure

### Project File (.mmp)

```xml
<?xml version="1.0"?>
<!DOCTYPE lmms-project>
<lmms-project type="song" version="1.0" creator="lmms-mcp">
  <head bpm="140" mastervol="100" timesig_numerator="4" timesig_denominator="4"/>
  <song>
    <trackcontainer type="song">
      <track type="0" name="Lead" muted="0" solo="0">
        <instrumenttrack vol="100" pan="0" basenote="57">
          <instrument name="tripleoscillator">
            <tripleoscillator wavetype0="0" vol0="100" .../>
          </instrument>
          <eldata .../>
          <chordcreator .../>
          <arpeggiator .../>
          <midiport .../>
          <fxchain .../>
        </instrumenttrack>
        <pattern type="1" name="Pattern 1" pos="0" len="192" steps="16">
          <note key="60" vol="100" pos="0" len="12" pan="0"/>
        </pattern>
      </track>
    </trackcontainer>
    <fxmixer>
      <fxchannel num="0" name="Master" volume="1">
        <fxchain numofeffects="0" enabled="0"/>
      </fxchannel>
    </fxmixer>
    <timeline lp0pos="0" lp1pos="192"/>
  </song>
</lmms-project>
```

### Track Types

- **Type 0**: Instrument track (synthesizer or sampler)
- **Type 1**: Beat/bassline track (contains sub-tracks)
- **Type 2**: Sample track
- **Type 5**: MIDI track
- **Type 6**: Automation track

### Pattern Types

- **Type 0**: Empty pattern (placeholder)
- **Type 1**: Pattern with notes

## Available Instruments

### Built-in Instruments

- **tripleoscillator**: 3-oscillator synthesizer
- **audiofileprocessor**: Sample playback
- **OpulenZ**: FM synthesizer
- **SID**: Commodore 64 chip emulation
- **ZynAddSubFX**: Advanced additive synth

### Drum Kits

- **tr808**: Roland TR-808 (Kick, Snare, Clave, Cowbell, etc.)
- **tr909**: Roland TR-909
- **cr78**: Roland CR-78

### Sample Categories

- `latin`: Latin guitar and brass loops
- `instruments`: Instrument loops (steel guitar, flute, bass)
- `stringsnpads`: String and pad loops
- `shapes`: Waveform shapes
- `beats`: Beat loops
- `basses`: Bass loops

## Testing

### Smoke Test
```bash
.venv/bin/python test/smoke.py
```
Exercises all 13 tools via stdio.

### Integration Test
```bash
.venv/bin/python test/integration.py
```
Full workflow: create → inspect → edit → render.

### Instrument Test
```bash
.venv/bin/python test/instruments.py
```
Tests instrument and sample catalog tools.

## Example Workflow

See `examples/create_beat.py` for a complete example that:
1. Creates a 4-track beat (kick, snare, hihat, bass)
2. Uses audiofileprocessor for drums
3. Uses tripleoscillator for bass
4. Renders to WAV

```bash
.venv/bin/python examples/create_beat.py
```

## Performance

- **Project creation**: <100ms
- **Project parsing**: <50ms
- **Rendering**: ~5 seconds for 4-bar beat
- **Server startup**: <500ms

## Limitations

1. **Rendering requires LMMS**: The `render_to_audio` tool requires LMMS to be installed
2. **No real-time audio**: Server works with project files, not live audio
3. **Single-threaded**: Server handles one request at a time
4. **No MIDI input**: Only works with project files, not live MIDI

## Future Enhancements

- [ ] Sample track support
- [ ] Beat/bassline pattern editing
- [ ] FX chain manipulation
- [ ] Automation track editing
- [ ] MIDI file import/export
- [ ] Preset management
- [ ] Batch rendering
- [ ] Project templates
