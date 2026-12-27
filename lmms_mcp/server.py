"""MCP server for LMMS music creation.

Exposes LMMS features via Model Context Protocol tools.
"""

from __future__ import annotations

import json
from typing import Any

from mcp.server.mcpserver import MCPServer

from .parser import load_project, parse_project
from .builder import create_minimal_project
from .editor import ProjectEditor
from .renderer import render_project, find_lmms_executable
from .instruments import (
    list_instruments as _list_instruments,
    list_drum_kits as _list_drum_kits,
    list_samples as _list_samples,
    get_instrument as _get_instrument,
    get_drum_sample_path as _get_drum_sample_path,
)

server = MCPServer(name="lmms-mcp", version="0.2.0")


# ── Project Creation ─────────────────────────────────────────────────

@server.tool()
def create_project(
    path: str,
    bpm: int = 140,
    mastervol: int = 100,
    masterpitch: int = 0,
    timesig: list[int] | None = None,
    tracks: list[dict[str, Any]] | None = None,
) -> dict:
    """Create a minimal valid LMMS .mmp project file.

    Args:
        path: Output file path for the .mmp project
        bpm: Tempo in beats per minute (default: 140)
        mastervol: Master volume 0-200 (default: 100)
        masterpitch: Master pitch in cents (default: 0)
        timesig: Time signature as [numerator, denominator] (default: [4, 4])
        tracks: List of track definitions. Each track can have:
            - name: Track name
            - type: 0=instrument, 1=beat/bassline, 6=automation
            - instrument: Instrument name (default: tripleoscillator)
            - patterns: List of patterns with notes

    Returns:
        Dictionary with path, bpm, trackCount, and other project info
    """
    timesig_tuple = tuple(timesig) if timesig else (4, 4)
    tracks = tracks or []

    create_minimal_project(
        path=path,
        bpm=bpm,
        mastervol=mastervol,
        masterpitch=masterpitch,
        timesig=timesig_tuple,
        tracks=tracks,
    )

    return {
        "path": path,
        "bpm": bpm,
        "mastervol": mastervol,
        "timesig": timesig_tuple,
        "trackCount": len(tracks),
    }


@server.tool()
def create_renderable_project(path: str, bpm: int = 140) -> dict:
    """Create a project that can be rendered to audio.

    Creates a minimal project with one instrument track and a pattern
    containing notes, which is the minimum required for rendering.

    Args:
        path: Output file path for the .mmp project
        bpm: Tempo in beats per minute (default: 140)

    Returns:
        Dictionary with path and project info
    """
    tracks = [{
        "name": "Lead",
        "type": 0,
        "instrument": "tripleoscillator",
        "patterns": [{
            "name": "Pattern 1",
            "pos": 0,
            "length": 192,
            "steps": 16,
            "notes": [
                {"key": 60, "vol": 100, "pos": 0, "len": 12},
                {"key": 64, "vol": 100, "pos": 12, "len": 12},
                {"key": 67, "vol": 100, "pos": 24, "len": 12},
                {"key": 72, "vol": 100, "pos": 36, "len": 12},
            ],
        }],
    }]

    create_minimal_project(
        path=path,
        bpm=bpm,
        tracks=tracks,
    )

    return {
        "path": path,
        "bpm": bpm,
        "trackCount": 1,
        "noteCount": 4,
    }


# ── Project Information ──────────────────────────────────────────────

@server.tool()
def project_info(path: str) -> dict:
    """Parse an LMMS .mmp project file and report detailed information.

    Args:
        path: Path to the .mmp project file

    Returns:
        Dictionary with project metadata, track info, and patterns
    """
    return load_project(path)


@server.tool()
def project_tracks(path: str) -> dict:
    """Get detailed information about all tracks in a project.

    Args:
        path: Path to the .mmp project file

    Returns:
        Dictionary with track details including instruments and patterns
    """
    info = parse_project(path)

    tracks = []
    for track in info.tracks:
        track_dict = {
            "index": track.index,
            "name": track.name,
            "type": track.track_type_label,
            "muted": track.muted,
            "solo": track.solo,
            "volume": track.volume,
            "pan": track.pan,
        }

        if track.instrument:
            track_dict["instrument"] = track.instrument.name

        if track.sample_src:
            track_dict["sample_src"] = track.sample_src

        track_dict["patterns"] = [
            {
                "name": p.name,
                "pos": p.pos,
                "length": p.length,
                "steps": p.steps,
                "type": p.type,
                "noteCount": len(p.notes),
            }
            for p in track.patterns
        ]

        if track.sub_tracks:
            track_dict["sub_tracks"] = [
                {
                    "index": s.index,
                    "name": s.name,
                    "sample_src": s.sample_src,
                    "patterns": [
                        {
                            "name": p.name,
                            "pos": p.pos,
                            "noteCount": len(p.notes),
                        }
                        for p in s.patterns
                    ],
                }
                for s in track.sub_tracks
            ]

        tracks.append(track_dict)

    return {
        "path": info.path,
        "trackCount": len(tracks),
        "tracks": tracks,
    }


@server.tool()
def project_patterns(path: str, track_index: int | None = None) -> dict:
    """Get detailed pattern and note information from a project.

    Args:
        path: Path to the .mmp project file
        track_index: Optional track index to filter patterns (None = all tracks)

    Returns:
        Dictionary with pattern details and notes
    """
    info = parse_project(path)

    patterns = []
    for track in info.tracks:
        if track_index is not None and track.index != track_index:
            continue

        for pattern in track.patterns:
            patterns.append({
                "trackIndex": track.index,
                "trackName": track.name,
                "patternName": pattern.name,
                "position": pattern.pos,
                "length": pattern.length,
                "steps": pattern.steps,
                "notes": [
                    {
                        "key": n.key,
                        "velocity": n.vol,
                        "position": n.pos,
                        "length": n.len,
                        "pan": n.pan,
                    }
                    for n in pattern.notes
                ],
            })

    return {
        "path": info.path,
        "patternCount": len(patterns),
        "patterns": patterns,
    }


# ── Project Editing ──────────────────────────────────────────────────

@server.tool()
def edit_project(path: str, operations: list[dict[str, Any]]) -> dict:
    """Edit an existing LMMS project with a list of operations.

    Args:
        path: Path to the .mmp project file
        operations: List of edit operations. Supported operations:
            - {"op": "set_bpm", "bpm": 120}
            - {"op": "set_master_volume", "volume": 80}
            - {"op": "set_time_signature", "numerator": 3, "denominator": 4}
            - {"op": "add_track", "name": "Bass", "type": 0, "instrument": "tripleoscillator"}
            - {"op": "remove_track", "index": 0}
            - {"op": "toggle_mute", "index": 0}
            - {"op": "toggle_solo", "index": 0}
            - {"op": "add_note", "track_index": 0, "pattern_pos": 0, "key": 60}

    Returns:
        Dictionary with success status and final project info
    """
    editor = ProjectEditor(path)

    results = []
    for op in operations:
        op_type = op.get("op")

        try:
            if op_type == "set_bpm":
                editor.set_bpm(op["bpm"])
                results.append({"op": op_type, "success": True})

            elif op_type == "set_master_volume":
                editor.set_master_volume(op["volume"])
                results.append({"op": op_type, "success": True})

            elif op_type == "set_time_signature":
                editor.set_time_signature(op["numerator"], op["denominator"])
                results.append({"op": op_type, "success": True})

            elif op_type == "add_track":
                idx = editor.add_track(
                    name=op.get("name", "Track"),
                    track_type=op.get("type", 0),
                    instrument=op.get("instrument", "tripleoscillator"),
                )
                results.append({"op": op_type, "success": True, "index": idx})

            elif op_type == "remove_track":
                success = editor.remove_track(op["index"])
                results.append({"op": op_type, "success": success})

            elif op_type == "toggle_mute":
                new_state = editor.toggle_track_mute(op["index"])
                results.append({"op": op_type, "success": True, "muted": new_state})

            elif op_type == "toggle_solo":
                new_state = editor.toggle_track_solo(op["index"])
                results.append({"op": op_type, "success": True, "soloed": new_state})

            elif op_type == "add_note":
                success = editor.add_note_to_pattern(
                    track_index=op["track_index"],
                    pattern_pos=op.get("pattern_pos", 0),
                    key=op["key"],
                    vol=op.get("vol", 100),
                    note_len=op.get("note_len", 12),
                    note_pos=op.get("note_pos", 0),
                    pan=op.get("pan", 0),
                )
                results.append({"op": op_type, "success": success})

            else:
                results.append({"op": op_type, "success": False, "error": "Unknown operation"})

        except Exception as e:
            results.append({"op": op_type, "success": False, "error": str(e)})

    editor.save()

    return {
        "path": path,
        "operations": results,
        "trackCount": editor.get_track_count(),
    }


# ── Rendering ────────────────────────────────────────────────────────

@server.tool()
def render_to_audio(
    project_path: str,
    output_path: str | None = None,
) -> dict:
    """Render an LMMS project to audio using LMMS CLI.

    Requires LMMS to be installed on the system.

    Args:
        project_path: Path to the .mmp project file
        output_path: Output audio file path (default: project with .wav extension)

    Returns:
        Dictionary with success status and output path
    """
    return render_project(project_path, output_path)


@server.tool()
def check_render_capability() -> dict:
    """Check if LMMS is available for rendering.

    Returns:
        Dictionary with availability status and LMMS path if found
    """
    lmms_path = find_lmms_executable()
    return {
        "available": lmms_path is not None,
        "lmms_path": lmms_path,
        "message": "LMMS found. Rendering is available." if lmms_path else "LMMS not found. Install LMMS to enable rendering.",
    }


# ── Instruments and Samples ──────────────────────────────────────────

@server.tool()
def list_available_instruments() -> dict:
    """List all available LMMS instruments.

    Returns:
        Dictionary with list of instruments and their metadata
    """
    instruments = _list_instruments()
    return {
        "count": len(instruments),
        "instruments": instruments,
    }


@server.tool()
def get_instrument_info(name: str) -> dict:
    """Get detailed information about a specific instrument.

    Args:
        name: Instrument name (e.g., 'tripleoscillator', 'audiofileprocessor')

    Returns:
        Dictionary with instrument details and parameters
    """
    inst = _get_instrument(name)
    if not inst:
        return {
            "found": False,
            "error": f"Instrument '{name}' not found",
        }

    return {
        "found": True,
        "name": inst.name,
        "display_name": inst.display_name,
        "category": inst.category,
        "description": inst.description,
        "params": inst.params,
    }


@server.tool()
def list_drum_kits() -> dict:
    """List available drum kits and their samples.

    Returns:
        Dictionary with drum kits and available samples
    """
    kits = _list_drum_kits()
    return {
        "count": len(kits),
        "drum_kits": kits,
    }


@server.tool()
def list_audio_samples(category: str | None = None) -> dict:
    """List available audio samples.

    Args:
        category: Optional category filter (e.g., 'latin', 'instruments', 'stringsnpads')

    Returns:
        Dictionary with list of samples
    """
    samples = _list_samples(category)
    return {
        "count": len(samples),
        "category": category,
        "samples": samples,
    }


@server.tool()
def get_drum_sample(kit_name: str, sample_name: str) -> dict:
    """Get the path to a specific drum sample.

    Args:
        kit_name: Drum kit name (e.g., 'tr808', 'tr909', 'cr78')
        sample_name: Sample name (e.g., 'Kick', 'Snare', 'Clave')

    Returns:
        Dictionary with sample path if found
    """
    sample_path = _get_drum_sample_path(kit_name, sample_name)
    if not sample_path:
        return {
            "found": False,
            "error": f"Sample '{sample_name}' not found in kit '{kit_name}'",
        }

    return {
        "found": True,
        "kit": kit_name,
        "sample": sample_name,
        "path": sample_path,
    }


# ── Entry Point ──────────────────────────────────────────────────────

def main():
    """Run the MCP server."""
    server.run()


if __name__ == "__main__":
    main()
