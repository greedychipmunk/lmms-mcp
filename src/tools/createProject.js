import { writeFileSync } from "node:fs";

// Minimal valid LMMS song, grounded in /usr/share/lmms/projects/templates/Empty.mpt
// and demo instrument tracks from /usr/share/lmms/projects/.
function trackXml(t) {
  const name = (t.name ?? "Track").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;");
  const instrument = t.instrument ?? "tripleoscillator";
  return `    <track muted="0" name="${name}" solo="0" type="0">
      <instrumenttrack pitch="0" fxch="0" basenote="57" usemasterpitch="1" pitchrange="1" vol="100" pan="0">
        <instrument name="${instrument}"/>
      </instrumenttrack>
    </track>`;
}

export function createProject({ path, bpm = 140, mastervol = 100, timesig = [4, 4], tracks = [] }) {
  const xml = `<?xml version="1.0"?>
<!DOCTYPE lmms-project>
<lmms-project type="song" version="1.0" creator="lmms-mcp" creatorversion="0.1.0">
  <head timesig_denominator="${timesig[1]}" bpm="${bpm}" masterpitch="0" mastervol="${mastervol}" timesig_numerator="${timesig[0]}"/>
  <song>
    <trackcontainer visible="1" width="600" height="300" type="song" x="6" y="5" maximized="0" minimized="0">
${tracks.map(trackXml).join("\n")}
    </trackcontainer>
    <fxmixer visible="1" width="561" height="332" x="5" y="310" maximized="0" minimized="0">
      <fxchannel num="0" muted="0" volume="1" name="Master" soloed="0">
        <fxchain numofeffects="0" enabled="0"/>
      </fxchannel>
    </fxmixer>
    <ControllerRackView visible="1" width="258" height="142" x="836" y="407" maximized="0" minimized="0"/>
    <pianoroll visible="0" width="640" height="480" x="1" y="1" maximized="0" minimized="0"/>
  </song>
</lmms-project>
`;
  writeFileSync(path, xml);
  return { path, bpm, mastervol, timesig, trackCount: tracks.length };
}
