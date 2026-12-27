import { readFileSync } from "node:fs";
import { parseStringPromise } from "xml2js";

const TRACK_TYPES = { 0: "instrument", 1: "beat/bassline", 2: "sample", 5: "midi", 6: "automation" };

export async function projectInfo({ path }) {
  const xml = readFileSync(path, "utf8");
  const doc = await parseStringPromise(xml, { explicitArray: true });
  const project = doc["lmms-project"];
  if (!project) throw new Error("not an LMMS project file (missing lmms-project root)");
  const head = project.head?.[0]?.$ ?? {};
  const containers = project.song?.[0]?.trackcontainer ?? [];
  const tracks = [];
  for (const c of containers) {
    for (const t of c.track ?? []) {
      const meta = t.$ ?? {};
      const instrumentEl = t.instrumenttrack?.[0]?.instrument?.[0]?.$;
      tracks.push({
        name: meta.name ?? "",
        type: TRACK_TYPES[meta.type] ?? `type-${meta.type ?? "?"}`,
        muted: meta.muted === "1",
        solo: meta.solo === "1",
        instrument: instrumentEl?.name ?? null,
      });
    }
  }
  return {
    path,
    type: project.$?.type ?? "song",
    creator: project.$?.creator ?? null,
    bpm: head.bpm ? Number(head.bpm) : null,
    mastervol: head.mastervol ? Number(head.mastervol) : null,
    timesig: head.timesig_numerator ? `${head.timesig_numerator}/${head.timesig_denominator}` : null,
    trackCount: tracks.length,
    tracks,
  };
}
