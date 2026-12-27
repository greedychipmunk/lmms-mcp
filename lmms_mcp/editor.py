"""Editor for LMMS .mmp project files.

Loads, modifies, and saves existing LMMS projects.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any


class ProjectEditor:
    """Edit an existing LMMS project file."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.tree = ET.parse(self.path)
        self.root = self.tree.getroot()
        self.song = self.root.find("song")
        self.container = self.song.find("trackcontainer") if self.song is not None else None

    def save(self, path: str | Path | None = None) -> None:
        """Save the project to disk."""
        if path:
            self.path = Path(path)
        ET.indent(self.tree, space="  ")
        self.tree.write(self.path, encoding="utf-8", xml_declaration=True)

    def set_bpm(self, bpm: int) -> None:
        """Set the project tempo."""
        head = self.root.find("head")
        if head is not None:
            head.set("bpm", str(bpm))

    def set_master_volume(self, volume: int) -> None:
        """Set the master volume."""
        head = self.root.find("head")
        if head is not None:
            head.set("mastervol", str(volume))

    def set_time_signature(self, numerator: int, denominator: int) -> None:
        """Set the time signature."""
        head = self.root.find("head")
        if head is not None:
            head.set("timesig_numerator", str(numerator))
            head.set("timesig_denominator", str(denominator))

    def add_track(
        self,
        name: str,
        track_type: int = 0,
        instrument: str = "tripleoscillator",
        patterns: list[dict[str, Any]] | None = None,
    ) -> int:
        """Add a new track and return its index."""
        if self.container is None:
            raise ValueError("No trackcontainer found in project")

        track_el = ET.Element("track", {
            "name": name,
            "type": str(track_type),
            "muted": "0",
            "solo": "0",
        })

        if track_type == 0:  # Instrument track
            self._add_instrument_track(track_el, instrument, patterns)
        elif track_type == 6:  # Automation
            self._add_automation_track(track_el, patterns)

        self.container.append(track_el)
        return len(self.container.findall("track")) - 1

    def _add_instrument_track(
        self,
        track_el: ET.Element,
        instrument: str,
        patterns: list[dict[str, Any]] | None = None,
    ) -> None:
        """Add instrument-specific elements to a track."""
        insttrack = ET.SubElement(track_el, "instrumenttrack", {
            "pitch": "0",
            "vol": "100",
            "fxch": "0",
            "pan": "0",
            "basenote": "57",
            "usemasterpitch": "1",
            "pitchrange": "1",
        })

        inst_el = ET.SubElement(insttrack, "instrument", {"name": instrument})

        # Minimal envelope/filter
        eldata = ET.SubElement(insttrack, "eldata", {
            "fwet": "0",
            "ftype": "0",
            "fres": "0.5",
            "fcut": "14000",
        })
        ET.SubElement(eldata, "elvol", {
            "att": "0", "dec": "0.5", "sustain": "0.5", "rel": "0.1",
            "latt": "0", "lamt": "0", "lspd": "0.1", "lspd_numerator": "4",
            "lspd_denominator": "4", "lshp": "0", "amt": "0", "ctlenvamt": "0",
            "hold": "0.5", "syncmode": "0", "userwavefile": "", "x100": "0",
            "pdel": "0", "lpdel": "0",
        })
        ET.SubElement(eldata, "elcut", {
            "att": "0", "dec": "0.5", "sustain": "0.5", "rel": "0.1",
            "latt": "0", "lamt": "0", "lspd": "0.1", "lspd_numerator": "4",
            "lspd_denominator": "4", "lshp": "0", "amt": "0", "ctlenvamt": "0",
            "hold": "0.5", "syncmode": "0", "userwavefile": "", "x100": "0",
            "pdel": "0", "lpdel": "0",
        })
        ET.SubElement(eldata, "elres", {
            "att": "0", "dec": "0.5", "sustain": "0.5", "rel": "0.1",
            "latt": "0", "lamt": "0", "lspd": "0.1", "lspd_numerator": "4",
            "lspd_denominator": "4", "lshp": "0", "amt": "0", "ctlenvamt": "0",
            "hold": "0.5", "syncmode": "0", "userwavefile": "", "x100": "0",
            "pdel": "0", "lpdel": "0",
        })

        ET.SubElement(insttrack, "chordcreator", {
            "chordrange": "1", "chord": "0", "chord-enabled": "0",
        })
        ET.SubElement(insttrack, "arpeggiator", {
            "arp": "0", "arpdir": "0", "arpgate": "100", "arptime": "100",
            "arptime_numerator": "4", "arptime_denominator": "4", "arprange": "1",
            "arpmode": "0", "arp-enabled": "0", "syncmode": "0",
        })
        ET.SubElement(insttrack, "midiport", {
            "inputchannel": "0", "inputcontroller": "0", "outputchannel": "1",
            "outputcontroller": "0", "outputprogram": "1", "basevelocity": "127",
            "fixedinputvelocity": "-1", "fixedoutputvelocity": "-1",
            "fixedoutputnote": "-1", "readable": "0", "writable": "0",
        })
        ET.SubElement(insttrack, "fxchain", {"numofeffects": "0", "enabled": "0"})

        # Add patterns
        if patterns:
            for pattern_def in patterns:
                pattern_el = ET.SubElement(track_el, "pattern", {
                    "name": pattern_def.get("name", ""),
                    "pos": str(pattern_def.get("pos", 0)),
                    "len": str(pattern_def.get("length", 192)),
                    "steps": str(pattern_def.get("steps", 16)),
                    "muted": "1" if pattern_def.get("muted", False) else "0",
                    "type": str(pattern_def.get("type", 1)),
                })
                for note_def in pattern_def.get("notes", []):
                    ET.SubElement(pattern_el, "note", {
                        "key": str(note_def.get("key", 60)),
                        "vol": str(note_def.get("vol", 100)),
                        "pos": str(note_def.get("pos", 0)),
                        "pan": str(note_def.get("pan", 0)),
                        "len": str(note_def.get("len", 12)),
                    })

    def _add_automation_track(
        self,
        track_el: ET.Element,
        patterns: list[dict[str, Any]] | None = None,
    ) -> None:
        """Add automation track elements."""
        ET.SubElement(track_el, "automationtrack")
        if patterns:
            for pattern_def in patterns:
                ap_el = ET.SubElement(track_el, "automationpattern", {
                    "prog": "0",
                    "mute": "0",
                    "name": pattern_def.get("name", ""),
                    "pos": str(pattern_def.get("pos", 0)),
                    "tens": "1",
                    "len": str(pattern_def.get("length", 192)),
                })
                for point in pattern_def.get("points", []):
                    ET.SubElement(ap_el, "time", {
                        "pos": str(point.get("pos", 0)),
                        "value": str(point.get("value", 0)),
                    })

    def remove_track(self, index: int) -> bool:
        """Remove a track by index. Returns True if successful."""
        if self.container is None:
            return False
        tracks = self.container.findall("track")
        if 0 <= index < len(tracks):
            self.container.remove(tracks[index])
            return True
        return False

    def toggle_track_mute(self, index: int) -> bool:
        """Toggle mute state of a track. Returns new mute state."""
        if self.container is None:
            return False
        tracks = self.container.findall("track")
        if 0 <= index < len(tracks):
            track = tracks[index]
            current = track.get("muted", "0") == "1"
            track.set("muted", "0" if current else "1")
            return not current
        return False

    def toggle_track_solo(self, index: int) -> bool:
        """Toggle solo state of a track. Returns new solo state."""
        if self.container is None:
            return False
        tracks = self.container.findall("track")
        if 0 <= index < len(tracks):
            track = tracks[index]
            current = track.get("solo", "0") == "1"
            track.set("solo", "0" if current else "1")
            return not current
        return False

    def add_note_to_pattern(
        self,
        track_index: int,
        pattern_pos: int,
        key: int,
        vol: int = 100,
        note_len: int = 12,
        note_pos: int = 0,
        pan: int = 0,
    ) -> bool:
        """Add a note to a pattern at a given position."""
        if self.container is None:
            return False

        tracks = self.container.findall("track")
        if not (0 <= track_index < len(tracks)):
            return False

        track = tracks[track_index]

        # Find or create pattern
        patterns = track.findall("pattern")
        target_pattern = None
        for pat in patterns:
            if int(pat.get("pos", "0")) == pattern_pos:
                target_pattern = pat
                break

        if target_pattern is None:
            # Create new pattern
            target_pattern = ET.SubElement(track, "pattern", {
                "name": "Default",
                "pos": str(pattern_pos),
                "len": "192",
                "steps": "16",
                "muted": "0",
                "type": "1",
            })

        # Add note
        ET.SubElement(target_pattern, "note", {
            "key": str(key),
            "vol": str(vol),
            "pos": str(note_pos),
            "pan": str(pan),
            "len": str(note_len),
        })
        return True

    def get_track_count(self) -> int:
        """Get the number of tracks."""
        if self.container is None:
            return 0
        return len(self.container.findall("track"))
