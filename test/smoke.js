// Smoke test: drive the server over stdio with JSON-RPC and exercise both tools.
import { spawn } from "node:child_process";
import { existsSync, unlinkSync } from "node:fs";

const child = spawn("node", ["src/index.js"], { stdio: ["pipe", "pipe", "inherit"] });
let buf = "";
const pending = new Map();
child.stdout.on("data", (d) => {
  buf += d;
  let nl;
  while ((nl = buf.indexOf("\n")) >= 0) {
    const line = buf.slice(0, nl).trim();
    buf = buf.slice(nl + 1);
    if (!line) continue;
    const msg = JSON.parse(line);
    if (pending.has(msg.id)) { pending.get(msg.id)(msg); pending.delete(msg.id); }
  }
});
const call = (id, method, params) => new Promise((res) => {
  pending.set(id, res);
  child.stdin.write(JSON.stringify({ jsonrpc: "2.0", id, method, params }) + "\n");
});

const target = "/tmp/lmms-mcp-smoke.mmp";
if (existsSync(target)) unlinkSync(target);

const init = await call(1, "initialize", {
  protocolVersion: "2024-11-05",
  capabilities: {},
  clientInfo: { name: "smoke", version: "0.0.0" },
});
child.stdin.write(JSON.stringify({ jsonrpc: "2.0", method: "notifications/initialized" }) + "\n");
console.log("initialize:", init.result.serverInfo.name, init.result.serverInfo.version);

const tools = await call(2, "tools/list", {});
const names = tools.result.tools.map((t) => t.name).sort();
console.log("tools:", names.join(", "));
if (JSON.stringify(names) !== JSON.stringify(["create_project", "project_info"])) throw new Error("tool list mismatch");

const created = await call(3, "tools/call", { name: "create_project", arguments: { path: target, bpm: 120 } });
console.log("create_project:", JSON.parse(created.result.content[0].text).path);
if (!existsSync(target)) throw new Error("project file not created");

const info = await call(4, "tools/call", { name: "project_info", arguments: { path: target } });
const parsed = JSON.parse(info.result.content[0].text);
console.log("project_info: bpm", parsed.bpm, "| tracks", parsed.trackCount, "| creator", parsed.creator);
if (parsed.bpm !== 120 || parsed.creator !== "lmms-mcp") throw new Error("project_info mismatch");

child.kill();
console.log("\nSMOKE TEST PASS");
process.exit(0);
