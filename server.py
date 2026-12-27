"""lmms-mcp: MCP server exposing LMMS project-file tools over stdio."""
import xml.etree.ElementTree as ET
from pathlib import Path

from mcp.server.mcpserver import MCPServer

TRACK_TYPES = {0: "instrument", 1: "beat/bassline", 2: "sample", 5: "midi", 6: "automation"}

server = MCPServer(name="lmms-mcp", version="0.1.0")


@server.tool()
def create_project(path: str, bpm: int = 140, mastervol: int = 100,
                   timesig: list[int] | None = None,
                   tracks: list[dict] | None = None) -> dict:
    """Create a minimal valid LMMS .mmp project file at the given path."""
    timesig = timesig or [4, 4]
    tracks = tracks or []

    def track_xml(t: dict) -> str:
        name = (t.get("name") or "Track").replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")
        instrument = t.get("instrument") or "tripleoscillator"
        return (
            '    <track muted="0" name="' + name + '" solo="0" type="0">\n'
            '      <instrumenttrack pitch="0" fxch="0" basenote="57" usemasterpitch="1" pitchrange="1" vol="100" pan="0">\n'
            '        <instrument name="' + instrument + '"/>\n'
            "      </instrumenttrack>\n"
            "    </track>"
        )

    body = "\n".join(track_xml(t) for t in tracks)
    xml = (
        '<?xml version="1.0"?>\n'
        "<!DOCTYPE lmms-project>\n"
        '<lmms-project type="song" version="1.0" creator="lmms-mcp" creatorversion="0.1.0">\n'
        '  <head timesig_denominator="' + str(timesig[1]) + '" bpm="' + str(bpm) +
        '" masterpitch="0" mastervol="' + str(mastervol) + '" timesig_numerator="' + str(timesig[0]) + '"/>\n'
        "  <song>\n"
        '    <trackcontainer visible="1" width="600" height="300" type="song" x="6" y="5" maximized="0" minimized="0">\n'
        + body + "\n"
        "    </trackcontainer>\n"
        '    <fxmixer visible="1" width="561" height="332" x="5" y="310" maximized="0" minimized="0">\n'
        '      <fxchannel num="0" muted="0" volume="1" name="Master" soloed="0">\n'
        '        <fxchain numofeffects="0" enabled="0"/>\n'
        "      </fxchannel>\n"
        "    </fxmixer>\n"
        '    <ControllerRackView visible="1" width="258" height="142" x="836" y="407" maximized="0" minimized="0"/>\n'
        '    <pianoroll visible="0" width="640" height="480" x="1" y="1" maximized="0" minimized="0"/>\n'
        "  </song>\n"
        "</lmms-project>\n"
    )
    Path(path).write_text(xml, encoding="utf-8")
    return {"path": path, "bpm": bpm, "mastervol": mastervol, "timesig": timesig, "trackCount": len(tracks)}


@server.tool()
def project_info(path: str) -> dict:
    """Parse an LMMS .mmp project file and report tempo, tracks and instruments."""
    root = ET.parse(path).getroot()
    if root.tag != "lmms-project":
        raise ValueError("not an LMMS project file (missing lmms-project root)")
    head = root.find("head")
    song = root.find("song")
    tracks = []
    for container in (song.findall("trackcontainer") if song is not None else []):
        for t in container.findall("track"):
            meta = t.attrib
            raw_type = meta.get("type", "?")
            if raw_type.isdigit():
                label = TRACK_TYPES.get(int(raw_type), "type-" + raw_type)
            else:
                label = "type-" + raw_type
            instrument_el = t.find("instrumenttrack/instrument")
            tracks.append({
                "name": meta.get("name", ""),
                "type": label,
                "muted": meta.get("muted") == "1",
                "solo": meta.get("solo") == "1",
                "instrument": instrument_el.get("name") if instrument_el is not None else None,
            })
    bpm = head.get("bpm") if head is not None else None
    mastervol = head.get("mastervol") if head is not None else None
    numerator = head.get("timesig_numerator") if head is not None else None
    return {
        "path": path,
        "type": root.get("type", "song"),
        "creator": root.get("creator"),
        "bpm": int(bpm) if bpm else None,
        "mastervol": int(mastervol) if mastervol else None,
        "timesig": (numerator + "/" + head.get("timesig_denominator")) if numerator else None,
        "trackCount": len(tracks),
        "tracks": tracks,
    }


if __name__ == "__main__":
    server.run()
