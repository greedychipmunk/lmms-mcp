"""Builder for LMMS .mmp project files.

Generates valid LMMS XML from Python data structures.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from typing import Any


def create_minimal_project(
    path: str,
    bpm: int = 140,
    mastervol: int = 100,
    masterpitch: int = 0,
    timesig: tuple[int, int] = (4, 4),
    tracks: list[dict[str, Any]] | None = None,
) -> str:
    """Create a minimal valid LMMS .mmp project file."""
    tracks = tracks or []

    # Build XML structure
    root = ET.Element("lmms-project", {
        "type": "song",
        "version": "1.0",
        "creator": "lmms-mcp",
        "creatorversion": "0.2.0",
    })

    head = ET.SubElement(root, "head", {
        "bpm": str(bpm),
        "mastervol": str(mastervol),
        "masterpitch": str(masterpitch),
        "timesig_numerator": str(timesig[0]),
        "timesig_denominator": str(timesig[1]),
    })

    song = ET.SubElement(root, "song")

    # Track container
    container = ET.SubElement(song, "trackcontainer", {
        "visible": "1",
        "width": "600",
        "height": "300",
        "type": "song",
        "x": "6",
        "y": "5",
        "maximized": "0",
        "minimized": "0",
    })

    # Add tracks
    for track_def in tracks:
        track_el = _build_track(track_def, container.index(container[0]) if len(container) > 0 else 0)
        container.append(track_el)

    # FX mixer (master channel)
    fxmixer = ET.SubElement(song, "fxmixer", {
        "visible": "1",
        "width": "561",
        "height": "332",
        "x": "5",
        "y": "310",
        "maximized": "0",
        "minimized": "0",
    })
    fxchannel = ET.SubElement(fxmixer, "fxchannel", {
        "num": "0",
        "muted": "0",
        "volume": "1",
        "name": "Master",
        "soloed": "0",
    })
    ET.SubElement(fxchannel, "fxchain", {
        "numofeffects": "0",
        "enabled": "0",
    })

    # Views
    ET.SubElement(song, "ControllerRackView", {
        "visible": "1",
        "width": "258",
        "height": "142",
        "x": "836",
        "y": "407",
        "maximized": "0",
        "minimized": "0",
    })
    ET.SubElement(song, "pianoroll", {
        "visible": "0",
        "width": "640",
        "height": "480",
        "x": "1",
        "y": "1",
        "maximized": "0",
        "minimized": "0",
    })

    # Timeline
    ET.SubElement(song, "timeline", {
        "lp0pos": "0",
        "lp1pos": "192",
        "lpstate": "0",
    })

    # Controllers
    ET.SubElement(song, "controllers")

    # Write to file
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(path, encoding="utf-8", xml_declaration=True)

    return path


def _build_track(track_def: dict[str, Any], index: int) -> ET.Element:
    """Build a single <track> element."""
    name = track_def.get("name", f"Track {index}")
    track_type = track_def.get("type", 0)
    muted = track_def.get("muted", False)
    solo = track_def.get("solo", False)
    volume = track_def.get("volume", 100)
    pan = track_def.get("pan", 0)

    track_el = ET.Element("track", {
        "name": name,
        "type": str(track_type),
        "muted": "1" if muted else "0",
        "solo": "1" if solo else "0",
    })

    if track_type == 0:  # Instrument track
        _build_instrument_track(track_el, track_def)
    elif track_type == 1:  # Beat/bassline
        _build_bassline_track(track_el, track_def)
    elif track_type == 6:  # Automation
        _build_automation_track(track_el, track_def)

    return track_el


def _build_instrument_track(track_el: ET.Element, track_def: dict[str, Any]) -> None:
    """Build an instrument track with instrument, patterns, and effects."""
    insttrack = ET.SubElement(track_el, "instrumenttrack", {
        "pitch": "0",
        "vol": str(track_def.get("volume", 100)),
        "fxch": "0",
        "pan": str(track_def.get("pan", 0)),
        "basenote": str(track_def.get("basenote", 57)),
        "usemasterpitch": "1",
        "pitchrange": "1",
    })

    # Instrument
    instrument = ET.SubElement(insttrack, "instrument", {
        "name": track_def.get("instrument", "tripleoscillator"),
    })

    # Add instrument-specific parameters
    inst_params = track_def.get("instrument_params", {})
    if inst_params:
        param_el = ET.SubElement(instrument, track_def.get("instrument", "tripleoscillator"))
        for key, value in inst_params.items():
            param_el.set(key, str(value))

    # Envelope and filter data
    eldata = ET.SubElement(insttrack, "eldata", {
        "fwet": "0",
        "ftype": "0",
        "fres": "0.5",
        "fcut": "14000",
    })
    ET.SubElement(eldata, "elvol", {
        "att": "0",
        "dec": "0.5",
        "sustain": "0.5",
        "rel": "0.1",
        "latt": "0",
        "lamt": "0",
        "lspd": "0.1",
        "lspd_numerator": "4",
        "lspd_denominator": "4",
        "lshp": "0",
        "amt": "0",
        "ctlenvamt": "0",
        "hold": "0.5",
        "syncmode": "0",
        "userwavefile": "",
        "x100": "0",
        "pdel": "0",
        "lpdel": "0",
    })
    ET.SubElement(eldata, "elcut", {
        "att": "0",
        "dec": "0.5",
        "sustain": "0.5",
        "rel": "0.1",
        "latt": "0",
        "lamt": "0",
        "lspd": "0.1",
        "lspd_numerator": "4",
        "lspd_denominator": "4",
        "lshp": "0",
        "amt": "0",
        "ctlenvamt": "0",
        "hold": "0.5",
        "syncmode": "0",
        "userwavefile": "",
        "x100": "0",
        "pdel": "0",
        "lpdel": "0",
    })
    ET.SubElement(eldata, "elres", {
        "att": "0",
        "dec": "0.5",
        "sustain": "0.5",
        "rel": "0.1",
        "latt": "0",
        "lamt": "0",
        "lspd": "0.1",
        "lspd_numerator": "4",
        "lspd_denominator": "4",
        "lshp": "0",
        "amt": "0",
        "ctlenvamt": "0",
        "hold": "0.5",
        "syncmode": "0",
        "userwavefile": "",
        "x100": "0",
        "pdel": "0",
        "lpdel": "0",
    })

    # Chord creator
    ET.SubElement(insttrack, "chordcreator", {
        "chordrange": "1",
        "chord": "0",
        "chord-enabled": "0",
    })

    # Arpeggiator
    ET.SubElement(insttrack, "arpeggiator", {
        "arp": "0",
        "arpdir": "0",
        "arpgate": "100",
        "arptime": "100",
        "arptime_numerator": "4",
        "arptime_denominator": "4",
        "arprange": "1",
        "arpmode": "0",
        "arp-enabled": "0",
        "syncmode": "0",
    })

    # MIDI port
    ET.SubElement(insttrack, "midiport", {
        "inputchannel": "0",
        "inputcontroller": "0",
        "outputchannel": "1",
        "outputcontroller": "0",
        "outputprogram": "1",
        "basevelocity": "127",
        "fixedinputvelocity": "-1",
        "fixedoutputvelocity": "-1",
        "fixedoutputnote": "-1",
        "readable": "0",
        "writable": "0",
    })

    # FX chain
    fxchain = ET.SubElement(insttrack, "fxchain", {
        "numofeffects": "0",
        "enabled": "0",
    })

    # Patterns
    for pattern_def in track_def.get("patterns", []):
        pattern_el = _build_pattern(pattern_def)
        track_el.append(pattern_el)


def _build_pattern(pattern_def: dict[str, Any]) -> ET.Element:
    """Build a <pattern> element."""
    pattern_el = ET.Element("pattern", {
        "name": pattern_def.get("name", ""),
        "pos": str(pattern_def.get("pos", 0)),
        "len": str(pattern_def.get("length", 192)),
        "steps": str(pattern_def.get("steps", 16)),
        "muted": "1" if pattern_def.get("muted", False) else "0",
        "type": str(pattern_def.get("type", 1)),
    })

    # Add notes
    for note_def in pattern_def.get("notes", []):
        ET.SubElement(pattern_el, "note", {
            "key": str(note_def.get("key", 60)),
            "vol": str(note_def.get("vol", 100)),
            "pos": str(note_def.get("pos", 0)),
            "pan": str(note_def.get("pan", 0)),
            "len": str(note_def.get("len", 12)),
        })

    return pattern_el


def _build_bassline_track(track_el: ET.Element, track_def: dict[str, Any]) -> None:
    """Build a beat/bassline track with sub-tracks."""
    bbtrack = ET.SubElement(track_el, "bbtrack")

    # Track container for sub-tracks
    sub_container = ET.SubElement(bbtrack, "trackcontainer", {
        "visible": "1",
        "width": "580",
        "height": "249",
        "type": "bbtrackcontainer",
        "x": "426",
        "y": "182",
        "maximized": "0",
        "minimized": "0",
    })

    # Sub-tracks
    for sub_idx, sub_track_def in enumerate(track_def.get("sub_tracks", [])):
        sub_track_el = _build_track(sub_track_def, sub_idx)
        sub_container.append(sub_track_el)

    # BBT metadata
    ET.SubElement(bbtrack, "bbtco", {
        "usestyle": "1",
        "muted": "0",
        "name": track_def.get("name", "Beat/Bassline 0"),
        "pos": "0",
        "len": str(track_def.get("length", 1536)),
        "color": "4282417407",
    })


def _build_automation_track(track_el: ET.Element, track_def: dict[str, Any]) -> None:
    """Build an automation track."""
    ET.SubElement(track_el, "automationtrack")

    # Add automation patterns
    for pattern_def in track_def.get("patterns", []):
        ap_el = ET.SubElement(track_el, "automationpattern", {
            "prog": "0",
            "mute": "0",
            "name": pattern_def.get("name", ""),
            "pos": str(pattern_def.get("pos", 0)),
            "tens": "1",
            "len": str(pattern_def.get("length", 192)),
        })
        # Add automation points
        for point in pattern_def.get("points", []):
            ET.SubElement(ap_el, "time", {
                "pos": str(point.get("pos", 0)),
                "value": str(point.get("value", 0)),
            })
