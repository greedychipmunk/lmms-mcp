#!/usr/bin/env python3
"""Example: Create a simple beat with drums and bass using lmms-mcp.

This demonstrates the full workflow:
1. Create a project
2. Add drum tracks using samples
3. Add a bass line
4. Render to audio
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECT = Path("/tmp/lmms-example-beat.mmp")
OUTPUT = Path("/tmp/lmms-example-beat.wav")

# Start server
child = subprocess.Popen(
    [sys.executable, "-m", "lmms_mcp.server"],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
    cwd=str(ROOT),
)


def call(method: str, params: dict = {}, tool_id: int = 0) -> dict:
    """Call an MCP method or tool."""
    req = {"jsonrpc": "2.0", "id": tool_id, "method": method, "params": params}
    child.stdin.write(json.dumps(req) + "\n")
    child.stdin.flush()
    return json.loads(child.stdout.readline())


def call_tool(name: str, arguments: dict = {}, tool_id: int = 0) -> dict:
    """Call an MCP tool."""
    return call("tools/call", {"name": name, "arguments": arguments}, tool_id)


def parse_result(response: dict) -> dict:
    """Parse tool result from MCP response."""
    return json.loads(response["result"]["content"][0]["text"])


# Clean up
for f in [PROJECT, OUTPUT]:
    if f.exists():
        f.unlink()

print("=== Creating Beat Example ===\n")

# Initialize
init = call("initialize", {
    "protocolVersion": "2024-11-05",
    "capabilities": {},
    "clientInfo": {"name": "beat-example", "version": "1.0"}
}, 1)
child.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
child.stdin.flush()
print("✓ Server initialized:", init["result"]["serverInfo"]["name"])

# Check render capability
check = call_tool("check_render_capability", {}, 2)
check_result = parse_result(check)
print("✓ Render capability:", check_result["available"])

if not check_result["available"]:
    print("⚠ LMMS not available, skipping render")
    child.kill()
    sys.exit(1)

# Create a project with a simple beat
print("\n--- Creating Project ---")

# First, let's see what drum samples are available
kits = call_tool("list_drum_kits", {}, 3)
kits_result = parse_result(kits)
print("Available drum kits:", [k["name"] for k in kits_result["drum_kits"]])

# Create project with basic structure
created = call_tool("create_project", {
    "path": str(PROJECT),
    "bpm": 120,
    "mastervol": 100,
    "tracks": [
        {
            "name": "Kick",
            "type": 0,
            "instrument": "audiofileprocessor",
            "instrument_params": {
                "src": "drumsynth/tr808/Kick.ds",
                "amp": "100",
            },
            "patterns": [
                {
                    "name": "Kick Pattern",
                    "pos": 0,
                    "length": 192,
                    "steps": 16,
                    "notes": [
                        {"key": 36, "vol": 120, "pos": 0, "len": 6},
                        {"key": 36, "vol": 100, "pos": 48, "len": 6},
                        {"key": 36, "vol": 110, "pos": 96, "len": 6},
                        {"key": 36, "vol": 100, "pos": 144, "len": 6},
                    ]
                }
            ]
        },
        {
            "name": "Snare",
            "type": 0,
            "instrument": "audiofileprocessor",
            "instrument_params": {
                "src": "drumsynth/tr808/Snare.ds",
                "amp": "90",
            },
            "patterns": [
                {
                    "name": "Snare Pattern",
                    "pos": 0,
                    "length": 192,
                    "steps": 16,
                    "notes": [
                        {"key": 38, "vol": 110, "pos": 24, "len": 6},
                        {"key": 38, "vol": 110, "pos": 120, "len": 6},
                    ]
                }
            ]
        },
        {
            "name": "HiHat",
            "type": 0,
            "instrument": "audiofileprocessor",
            "instrument_params": {
                "src": "drumsynth/tr808/Hat_c.ds",
                "amp": "80",
            },
            "patterns": [
                {
                    "name": "HiHat Pattern",
                    "pos": 0,
                    "length": 192,
                    "steps": 16,
                    "notes": [
                        {"key": 42, "vol": 70, "pos": i * 12, "len": 3}
                        for i in range(16)
                    ]
                }
            ]
        },
        {
            "name": "Bass",
            "type": 0,
            "instrument": "tripleoscillator",
            "patterns": [
                {
                    "name": "Bass Pattern",
                    "pos": 0,
                    "length": 192,
                    "steps": 16,
                    "notes": [
                        {"key": 36, "vol": 100, "pos": 0, "len": 24},
                        {"key": 36, "vol": 90, "pos": 48, "len": 24},
                        {"key": 39, "vol": 95, "pos": 96, "len": 24},
                        {"key": 41, "vol": 90, "pos": 144, "len": 24},
                    ]
                }
            ]
        }
    ]
}, 4)

created_result = parse_result(created)
print("✓ Project created:", created_result["path"])
print("  Tracks:", created_result["trackCount"])

# Get project info
info = call_tool("project_info", {"path": str(PROJECT)}, 5)
info_result = parse_result(info)
print("\n--- Project Info ---")
print("BPM:", info_result["bpm"])
print("Tracks:", info_result["trackCount"])
for track in info_result["tracks"]:
    print(f"  - {track['name']} ({track['type_label']})")
    if "instrument" in track:
        print(f"    Instrument: {track['instrument']['name']}")
    if track.get("patterns"):
        print(f"    Patterns: {len(track['patterns'])}")

# Render to audio
print("\n--- Rendering ---")
render = call_tool("render_to_audio", {
    "project_path": str(PROJECT),
    "output_path": str(OUTPUT)
}, 6)
render_result = parse_result(render)

if render_result["success"]:
    print("✓ Rendered successfully!")
    print("  Output:", render_result["output_path"])
    print("  Size:", OUTPUT.stat().st_size, "bytes")
else:
    print("⚠ Render failed:", render_result.get("error"))

child.kill()
print("\n=== Example Complete ===")
