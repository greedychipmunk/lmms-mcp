# AGENTS.md — notes for agents working on lmms-mcp

## Verified facts (do not re-derive)

- The MCP TypeScript SDK (`@modelcontextprotocol/sdk`) is **ESM-only**. CommonJS `require()` fails with `ERR_PACKAGE_PATH_NOT_EXPORTED`. Use `"type": "module"` and import from `@modelcontextprotocol/sdk/server/mcp.js` + `@modelcontextprotocol/sdk/server/stdio.js`.
- The public API is `new McpServer({name, version})` + `server.registerTool(name, {title, description, inputSchema}, handler)` + `await server.connect(new StdioServerTransport())`. There is no `createMcpServer` or `addTransport`.
- Minimal valid `.mmp`: `lmms-project` root (type="song" version="1.0") + `head` (bpm, mastervol, timesig) + `song`/`trackcontainer` + `fxmixer`. LMMS loads this but **refuses to render** ("project is empty").
- Minimal **renderable** project: an instrument track (`type="0"`) containing an `instrumenttrack` (with `<instrument name="..."/>`) plus a pattern (`type="1"`, len, steps, pos) containing at least one `note` (key, vol, len, pos). Verified: renders a WAV via `lmms -r`.
- Headless render: `lmms -r file.mmp -o out.wav` works on this server (no GUI/audio needed).
- Real reference XML: `/usr/share/lmms/projects/templates/Empty.mpt`, `/usr/share/lmms/projects/demos/*.mmp`.
- Smoke test: `npm run smoke` drives the server over stdio and exercises both tools; keep it green in every commit.

## Working rules

- No sudo on this box. If a task needs root, report it instead of failing silently.
- npm installs need `--omit=optional --ignore-scripts` (node-gyp fails otherwise on this host).
- Write files in small chunks (≤40 lines per Write call); extend with Edit. Never pad or repeat content.
- Small commits with descriptive messages. Keep README and this file current.
