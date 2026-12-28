"""Test instrument and sample catalog tools."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

child = subprocess.Popen(
    [sys.executable, "-m", "lmms_mcp.server"],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
    cwd=str(ROOT),
)


def call(req: dict) -> dict:
    child.stdin.write(json.dumps(req) + "\n")
    child.stdin.flush()
    return json.loads(child.stdout.readline())


# Initialize
init = call({"jsonrpc": "2.0", "id": 1, "method": "initialize",
             "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                        "clientInfo": {"name": "instrument-test", "version": "0.0.0"}}})
child.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
child.stdin.flush()
print("✓ Initialized")

# Test list_available_instruments
instruments = call({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                    "params": {"name": "list_available_instruments", "arguments": {}}})
inst_payload = json.loads(instruments["result"]["content"][0]["text"])
print("✓ Instruments:", inst_payload["count"], "available")
assert inst_payload["count"] >= 1

# Test get_instrument_info
inst_info = call({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                  "params": {"name": "get_instrument_info",
                             "arguments": {"name": "tripleoscillator"}}})
inst_info_payload = json.loads(inst_info["result"]["content"][0]["text"])
print("✓ Instrument info:", inst_info_payload["display_name"])
assert inst_info_payload["found"]
assert inst_info_payload["name"] == "tripleoscillator"

# Drum-kit and sample assertions require an LMMS installation with bundled
# samples; skip them when LMMS data is absent (e.g. CI runners).
LMMS_SAMPLES = Path("/usr/share/lmms/samples")
has_lmms_data = LMMS_SAMPLES.exists()

# Test list_drum_kits
drum_kits = call({"jsonrpc": "2.0", "id": 4, "method": "tools/call",
                  "params": {"name": "list_drum_kits", "arguments": {}}})
kits_payload = json.loads(drum_kits["result"]["content"][0]["text"])
print("✓ Drum kits:", kits_payload["count"], "available")
if has_lmms_data:
    assert kits_payload["count"] >= 1

# Test list_audio_samples
samples = call({"jsonrpc": "2.0", "id": 5, "method": "tools/call",
                "params": {"name": "list_audio_samples",
                           "arguments": {"category": "latin"}}})
samples_payload = json.loads(samples["result"]["content"][0]["text"])
print("✓ Latin samples:", samples_payload["count"])
if has_lmms_data:
    assert samples_payload["count"] >= 1

# Test get_drum_sample
drum_sample = call({"jsonrpc": "2.0", "id": 6, "method": "tools/call",
                    "params": {"name": "get_drum_sample",
                               "arguments": {"kit_name": "tr808", "sample_name": "Kick"}}})
sample_payload = json.loads(drum_sample["result"]["content"][0]["text"])
print("✓ TR-808 Kick sample:", sample_payload["found"])
if sample_payload["found"]:
    assert Path(sample_payload["path"]).exists()

child.kill()
print()
print("INSTRUMENT TEST PASS")
