"""Parser for LMMS .mmp project files.

Reads LMMS project XML and returns structured Python data structures.
Handles all track types: instrument, beat/bassline, sample, midi, automation.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


# ── Data classes ──────────────────────────────────────────────────────

@dataclass
class Note:
    key: int
    vol: int
    pos: int
    pan: int = 0
    len: int = 12


@dataclass
class Pattern:
    name: str
    pos: int
    length: int  # "len" attribute — total pulse length
    steps: int = 16
    muted: bool = False
    type: int = 1  # 0 = empty, 1 = contains notes
    notes: list[Note] = field(default_factory=list)


@dataclass
class InstrumentInfo:
    name: str
    # instrument-specific params (key=value)
    params: dict[str, str] = field(default_factory=dict)


@dataclass
class TrackInfo:
    index: int
    name: str
    track_type: int
    track_type_label: str
    muted: bool
    solo: bool
    instrument: Optional[InstrumentInfo] = None
    patterns: list[Pattern] = field(default_factory=list)
    # For bbtrack sub-tracks (type=1)
    sub_tracks: list[TrackInfo] = field(default_factory=list)
    # For audiofileprocessor (sample tracks)
    sample_src: Optional[str] = None
    # Volume and pan
    volume: int = 100
    pan: int = 0


@dataclass
class AutomationPoint:
    name: str
    pos: int
    value: int | None = None


@dataclass
class AutomationPattern:
    name: str
    pos: int
    length: int
    points: list[AutomationPoint] = field(default_factory=list)


@dataclass
class AutomationTrack:
    name: str
    patterns: list[AutomationPattern] = field(default_factory=list)


@dataclass
class BBTInfo:
    """Beat/bassline track metadata."""
    use_style: bool = True
    color: int = 0x323232FF
    length: int = 1536  # total pulses


@dataclass
class FXChain:
    """Effects chain on a track."""
    enabled: bool = False
    num_effects: int = 0
    effects: list[dict] = field(default_factory=list)


@dataclass
class ProjectInfo:
    path: str
    project_type: str = "song"
    version: str = "1.0"
    creator: Optional[str] = None
    creator_version: Optional[str] = None
    bpm: Optional[int] = None
    mastervol: Optional[int] = None
    masterpitch: Optional[int] = None
    timesig: Optional[str] = None
    track_count: int = 0
    tracks: list[TrackInfo] = field(default_factory=list)
    automation_tracks: list[AutomationTrack] = field(default_factory=list)
    bb_tracks: list[BBTInfo] = field(default_factory=list)
    fx_mix_ch: int = 0  # master channel
    timeline_lp0: int = 0
    timeline_lp1: int = 192
    notes: str = ""  # project notes


# ── Constants ─────────────────────────────────────────────────────────

TRACK_TYPE_LABELS = {
    0: "instrument",
    1: "beat/bassline",
    2: "sample",
    3: "effect",
    4: "global",
    5: "midi",
    6: "automation",
    7: "controller",
}


# ── Public API ────────────────────────────────────────────────────────

def parse_project(path: str | Path) -> ProjectInfo:
    """Parse an LMMS .mmp project file and return structured info."""
    path = Path(path)
    root = ET.parse(path).getroot()

    if root.tag != "lmms-project":
        raise ValueError(f"not an LMMS project file (expected lmms-project root, got {root.tag})")

    info = ProjectInfo(
        path=str(path),
        project_type=root.get("type", "song"),
        version=root.get("version", "1.0"),
        creator=root.get("creator"),
        creator_version=root.get("creatorversion"),
    )

    # Head
    head = root.find("head")
    if head is not None:
        bpm = head.get("bpm")
        if bpm:
            info.bpm = int(bpm)
        mv = head.get("mastervol")
        if mv:
            info.mastervol = int(mv)
        mp = head.get("masterpitch")
        if mp:
            info.masterpitch = int(mp)
        num = head.get("timesig_numerator")
        den = head.get("timesig_denominator")
        if num and den:
            info.timesig = f"{num}/{den}"

    song = root.find("song")
    if song is None:
        return info

    # Timeline
    tl = song.find("timeline")
    if tl is not None:
        lp0 = tl.get("lp0pos")
        lp1 = tl.get("lp1pos")
        if lp0:
            info.timeline_lp0 = int(lp0)
        if lp1:
            info.timeline_lp1 = int(lp1)

    # Project notes
    pn = song.find("projectnotes")
    if pn is not None:
        info.notes = ET.tostring(pn, encoding="unicode")

    # Track container
    container = song.find("trackcontainer")
    if container is not None:
        idx = 0
        for track_el in container.findall("track"):
            ti = _parse_track(track_el, idx)
            if ti.track_type_label == "automation":
                at = _parse_automation_track(track_el)
                info.automation_tracks.append(at)
            else:
                info.tracks.append(ti)
                if ti.track_type_label == "beat/bassline":
                    info.bb_tracks.append(ti._bbt)
            idx += 1

    info.track_count = len(info.tracks) + len(info.automation_tracks)

    return info


def _parse_track(track_el: ET.Element, index: int) -> TrackInfo:
    """Parse a single <track> element."""
    meta = track_el.attrib
    track_type = int(meta.get("type", "0"))
    label = TRACK_TYPE_LABELS.get(track_type, f"type-{track_type}")

    ti = TrackInfo(
        index=index,
        name=meta.get("name", f"Track {index}"),
        track_type=track_type,
        track_type_label=label,
        muted=meta.get("muted") == "1",
        solo=meta.get("solo") == "1",
        volume=int(meta.get("vol", meta.get("volume", "100"))),
        pan=int(meta.get("pan", "0")),
    )

    # Instrument info
    inst_el = track_el.find("instrumenttrack/instrument")
    if inst_el is not None:
        inst = InstrumentInfo(name=inst_el.get("name", ""))
        # Collect instrument params
        for child in inst_el:
            inst.params[child.tag] = {**child.attrib}
        ti.instrument = inst

    # Audio file source (sample tracks)
    afp_el = track_el.find("instrumenttrack/instrument/audiofileprocessor")
    if afp_el is not None:
        ti.sample_src = afp_el.get("src", "")

    # Patterns
    for pat_el in track_el.findall("pattern"):
        pat = _parse_pattern(pat_el)
        ti.patterns.append(pat)

    # Sub-tracks (for bbtrack)
    if track_type == 1:
        bb = track_el.find("bbtrack")
        if bb is not None:
            ti._bbt = _parse_bbt(bb)
            sub_container = bb.find("trackcontainer")
            if sub_container is not None:
                sub_idx = 0
                for sub_el in sub_container.findall("track"):
                    sub_ti = _parse_track(sub_el, index=sub_idx)
                    ti.sub_tracks.append(sub_ti)
                    sub_idx += 1

    return ti


def _parse_pattern(pat_el: ET.Element) -> Pattern:
    """Parse a <pattern> element."""
    notes = []
    for note_el in pat_el.findall("note"):
        notes.append(Note(
            key=int(note_el.get("key", "0")),
            vol=int(note_el.get("vol", "100")),
            pos=int(note_el.get("pos", "0")),
            pan=int(note_el.get("pan", "0")),
            len=int(note_el.get("len", "12")),
        ))
    return Pattern(
        name=pat_el.get("name", ""),
        pos=int(pat_el.get("pos", "0")),
        length=int(pat_el.get("len", "192")),
        steps=int(pat_el.get("steps", "16")),
        muted=pat_el.get("muted") == "1",
        type=int(pat_el.get("type", "0")),
        notes=notes,
    )


def _parse_bbt(bb_el: ET.Element) -> BBTInfo:
    """Parse a <bbtrack> element."""
    return BBTInfo(
        use_style=bb_el.get("usestyle", "1") == "1",
        color=int(bb_el.get("color", "0x323232FF")),
        length=int(bb_el.get("len", "1536")),
    )


def _parse_automation_track(track_el: ET.Element) -> AutomationTrack:
    """Parse an automation track and its patterns."""
    name = track_el.get("name", "Automation track")
    patterns = []
    for ap_el in track_el.findall("automationpattern"):
        points = []
        for tp_el in ap_el.findall("time"):
            points.append(AutomationPoint(
                name=ap_el.get("name", ""),
                pos=int(tp_el.get("pos", "0")),
                value=int(tp_el.get("value", "0")),
            ))
        patterns.append(AutomationPattern(
            name=ap_el.get("name", ""),
            pos=int(ap_el.get("pos", "0")),
            length=int(ap_el.get("len", "192")),
            points=points,
        ))
    return AutomationTrack(name=name, patterns=patterns)


def load_project(path: str | Path) -> dict:
    """Load and serialize a project as a dict for JSON serialization."""
    info = parse_project(path)
    return _project_to_dict(info)


def _project_to_dict(info: ProjectInfo) -> dict:
    """Convert a ProjectInfo to a JSON-serializable dict."""
    tracks = []
    for t in info.tracks:
        td = {
            "index": t.index,
            "name": t.name,
            "type": t.track_type,
            "type_label": t.track_type_label,
            "muted": t.muted,
            "solo": t.solo,
            "volume": t.volume,
            "pan": t.pan,
            "patterns": [],
        }
        if t.instrument:
            td["instrument"] = {
                "name": t.instrument.name,
                "params": {k: str(v) for k, v in t.instrument.params.items()},
            }
        if t.sample_src:
            td["sample_src"] = t.sample_src
        for p in t.patterns:
            pd = {
                "name": p.name,
                "pos": p.pos,
                "length": p.length,
                "steps": p.steps,
                "muted": p.muted,
                "type": p.type,
                "notes": [
                    {"key": n.key, "vol": n.vol, "pos": n.pos, "pan": n.pan, "len": n.len}
                    for n in p.notes
                ],
            }
            td["patterns"].append(pd)
        if t.sub_tracks:
            td["sub_tracks"] = [
                {
                    "index": s.index,
                    "name": s.name,
                    "muted": s.muted,
                    "sample_src": s.sample_src,
                    "patterns": [
                        {
                            "name": p.name,
                            "pos": p.pos,
                            "length": p.length,
                            "steps": p.steps,
                            "muted": p.muted,
                            "type": p.type,
                            "notes": [
                                {"key": n.key, "vol": n.vol, "pos": n.pos, "pan": n.pan, "len": n.len}
                                for n in p.notes
                            ],
                        }
                        for p in s.patterns
                    ],
                }
                for s in t.sub_tracks
            ]
        tracks.append(td)

    return {
        "path": info.path,
        "type": info.project_type,
        "version": info.version,
        "creator": info.creator,
        "bpm": info.bpm,
        "mastervol": info.mastervol,
        "masterpitch": info.masterpitch,
        "timesig": info.timesig,
        "trackCount": info.track_count,
        "tracks": tracks,
        "timeline": {
            "loop_start": info.timeline_lp0,
            "loop_end": info.timeline_lp1,
        },
    }
