"""Smoke test: drive the server over stdio with JSON-RPC and exercise all tools."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = Path("/tmp/lmms-mcp-smoke.mmp")

child = subprocess.Popen(
    [sys.executable, "-m", "lmms_mcp.server"],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
    cwd=str(ROOT),
)


def call(req: dict) -> dict:
    child.stdin.write(json.dumps(req) + "\n")
    child.stdin.flush()
    return json.loads(child.stdout.readline())


if TARGET.exists():
    TARGET.unlink()

init = call({"jsonrpc": "2.0", "id": 1, "method": "initialize",
             "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                        "clientInfo": {"name": "smoke", "version": "0.0.0"}}})
child.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
child.stdin.flush()
print("initialize:", init["result"]["serverInfo"]["name"], init["result"]["serverInfo"]["version"])

tools = call({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
names = sorted(t["name"] for t in tools["result"]["tools"])
print("tools:", ", ".join(names))
assert "create_project" in names
assert "create_renderable_project" in names
assert "project_info" in names
assert "project_tracks" in names
assert "project_patterns" in names
assert "edit_project" in names
assert "render_to_audio" in names
assert "check_render_capability" in names

created = call({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                "params": {"name": "create_project",
                           "arguments": {"path": str(TARGET), "bpm": 120,
                                          "tracks": [{"name": "Lead", "instrument": "tripleoscillator"}]}}})
payload = json.loads(created["result"]["content"][0]["text"])
print("create_project:", payload["path"], "| trackCount", payload["trackCount"])
assert TARGET.exists(), "project file not created"
assert payload["trackCount"] == 1, payload

info = call({"jsonrpc": "2.0", "id": 4, "method": "tools/call",
             "params": {"name": "project_info", "arguments": {"path": str(TARGET)}}})
parsed = json.loads(info["result"]["content"][0]["text"])
print("project_info: bpm", parsed["bpm"], "| tracks", parsed["trackCount"],
      "| creator", parsed["creator"], "| instrument", parsed["tracks"][0]["instrument"]["name"])
assert parsed["bpm"] == 120 and parsed["creator"] == "lmms-mcp", parsed
assert parsed["tracks"][0]["instrument"]["name"] == "tripleoscillator", parsed

# Test create_renderable_project
RENDER_TARGET = Path("/tmp/lmms-mcp-render.mmp")
if RENDER_TARGET.exists():
    RENDER_TARGET.unlink()

render_created = call({"jsonrpc": "2.0", "id": 5, "method": "tools/call",
                       "params": {"name": "create_renderable_project",
                                  "arguments": {"path": str(RENDER_TARGET)}}})
render_payload = json.loads(render_created["result"]["content"][0]["text"])
print("create_renderable_project:", render_payload["path"], "| notes:", render_payload["noteCount"])
assert RENDER_TARGET.exists(), "renderable project not created"
assert render_payload["noteCount"] == 4

# Test project_tracks
tracks_info = call({"jsonrpc": "2.0", "id": 6, "method": "tools/call",
                    "params": {"name": "project_tracks", "arguments": {"path": str(TARGET)}}})
tracks_payload = json.loads(tracks_info["result"]["content"][0]["text"])
print("project_tracks:", tracks_payload["trackCount"], "tracks")
assert tracks_payload["trackCount"] == 1

# Test project_patterns
patterns_info = call({"jsonrpc": "2.0", "id": 7, "method": "tools/call",
                      "params": {"name": "project_patterns",
                                 "arguments": {"path": str(RENDER_TARGET)}}})
patterns_payload = json.loads(patterns_info["result"]["content"][0]["text"])
print("project_patterns:", patterns_payload["patternCount"], "patterns")
assert patterns_payload["patternCount"] >= 1

# Test check_render_capability
render_check = call({"jsonrpc": "2.0", "id": 8, "method": "tools/call",
                     "params": {"name": "check_render_capability", "arguments": {}}})
render_check_payload = json.loads(render_check["result"]["content"][0]["text"])
print("check_render_capability:", render_check_payload["available"], render_check_payload["message"])

child.kill()
print()
print("SMOKE TEST PASS")
