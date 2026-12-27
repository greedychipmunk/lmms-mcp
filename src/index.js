import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";
import { createProject } from "./tools/createProject.js";
import { projectInfo } from "./tools/projectInfo.js";

const server = new McpServer({ name: "lmms-mcp", version: "0.1.0" });

server.registerTool(
  "create_project",
  {
    title: "Create LMMS project",
    description: "Create a minimal valid LMMS .mmp project file at the given path.",
    inputSchema: {
      path: z.string().describe("Absolute path for the new .mmp file"),
      bpm: z.number().min(20).max(400).default(140).describe("Tempo in BPM"),
      mastervol: z.number().min(0).max(200).default(100).describe("Master volume"),
      timesig: z.array(z.number()).length(2).default([4, 4]).describe("Time signature [numerator, denominator]"),
      tracks: z.array(z.object({
        name: z.string().default("Track").describe("Track name"),
        instrument: z.string().default("tripleoscillator").describe("LMMS instrument name (e.g. tripleoscillator, kicker, audiofileprocessor)"),
      })).default([]).describe("Instrument tracks to create"),
    },
  },
  async ({ path, ...opts }) => ({
    content: [{ type: "text", text: JSON.stringify(createProject({ path, ...opts }), null, 2) }],
  })
);

server.registerTool(
  "project_info",
  {
    title: "Inspect LMMS project",
    description: "Parse an LMMS .mmp project file and report tempo, tracks and instruments.",
    inputSchema: { path: z.string().describe("Absolute path of the .mmp file to inspect") },
  },
  async ({ path }) => ({
    content: [{ type: "text", text: JSON.stringify(await projectInfo({ path }), null, 2) }],
  })
);

await server.connect(new StdioServerTransport());
