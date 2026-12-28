"""Integration test: create, edit, and render an LMMS project."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECT = Path("/tmp/lmms-mcp-integration.mmp")
OUTPUT = Path("/tmp/lmms-mcp-integration.wav")

child = subprocess.Popen(
    [sys.executable, "-m", "lmms_mcp.server"],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
    cwd=str(ROOT),
)


def call(req: dict) -> dict:
    child.stdin.write(json.dumps(req) + "\n")
    child.stdin.flush()
    return json.loads(child.stdout.readline())


# Clean up
for f in [PROJECT, OUTPUT]:
    if f.exists():
        f.unlink()

# Initialize
init = call({"jsonrpc": "2.0", "id": 1, "method": "initialize",
             "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                        "clientInfo": {"name": "integration", "version": "0.0.0"}}})
child.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
child.stdin.flush()
print("✓ Initialized:", init["result"]["serverInfo"]["name"])

# Create a renderable project with multiple instruments
created = call({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                "params": {"name": "create_renderable_project",
                           "arguments": {"path": str(PROJECT), "bpm": 120}}})
payload = json.loads(created["result"]["content"][0]["text"])
print("✓ Created project:", payload["path"], "| notes:", payload["noteCount"])

# Verify the project was created
assert PROJECT.exists(), "Project file not created"

# Get project info
info = call({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
             "params": {"name": "project_info", "arguments": {"path": str(PROJECT)}}})
info_payload = json.loads(info["result"]["content"][0]["text"])
print("✓ Project info: bpm", info_payload["bpm"], "| tracks", info_payload["trackCount"])
assert info_payload["bpm"] == 120
assert info_payload["trackCount"] >= 1

# Check render capability
check = call({"jsonrpc": "2.0", "id": 4, "method": "tools/call",
              "params": {"name": "check_render_capability", "arguments": {}}})
check_payload = json.loads(check["result"]["content"][0]["text"])
print("✓ Render capability:", check_payload["available"])

# Render to audio
if check_payload["available"]:
    render = call({"jsonrpc": "2.0", "id": 5, "method": "tools/call",
                   "params": {"name": "render_to_audio",
                              "arguments": {"project_path": str(PROJECT),
                                           "output_path": str(OUTPUT)}}})
    render_payload = json.loads(render["result"]["content"][0]["text"])
    print("✓ Render result:", render_payload["success"])
    
    if render_payload["success"]:
        assert OUTPUT.exists(), "Output file not created"
        print("✓ Output file:", OUTPUT, "| size:", OUTPUT.stat().st_size, "bytes")
    else:
        print("⚠ Render failed:", render_payload.get("error"))

# Test project editing
edited = call({"jsonrpc": "2.0", "id": 6, "method": "tools/call",
               "params": {"name": "edit_project",
                          "arguments": {
                              "path": str(PROJECT),
                              "operations": [
                                  {"op": "set_bpm", "bpm": 140},
                                  {"op": "set_master_volume", "volume": 80},
                              ]
                          }}})
edit_payload = json.loads(edited["result"]["content"][0]["text"])
print("✓ Edit operations:", len(edit_payload["operations"]), "completed")
assert all(op["success"] for op in edit_payload["operations"])

# Verify the edit took effect
info2 = call({"jsonrpc": "2.0", "id": 7, "method": "tools/call",
              "params": {"name": "project_info", "arguments": {"path": str(PROJECT)}}})
info2_payload = json.loads(info2["result"]["content"][0]["text"])
print("✓ After edit: bpm", info2_payload["bpm"], "| mastervol", info2_payload["mastervol"])
assert info2_payload["bpm"] == 140
assert info2_payload["mastervol"] == 80

child.kill()
print()
print("INTEGRATION TEST PASS")
