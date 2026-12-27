"""Smoke test: drive the server over stdio with JSON-RPC and exercise both tools."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = Path("/tmp/lmms-mcp-smoke.mmp")

child = subprocess.Popen(
    [str(ROOT / ".venv/bin/python"), str(ROOT / "server.py")],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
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
assert names == ["create_project", "project_info"], names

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
      "| creator", parsed["creator"], "| instrument", parsed["tracks"][0]["instrument"])
assert parsed["bpm"] == 120 and parsed["creator"] == "lmms-mcp", parsed
assert parsed["tracks"][0]["instrument"] == "tripleoscillator", parsed

child.kill()
print()
print("SMOKE TEST PASS")
