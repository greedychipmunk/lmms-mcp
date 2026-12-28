#!/bin/bash
# Run all tests for lmms-mcp
#
# Uses the active Python interpreter. If a .venv exists in the repo root,
# prefer it; otherwise fall back to whatever python3 is on PATH.

set -e

cd "$(dirname "$0")"

if [ -x ".venv/bin/python" ]; then
    PYTHON=".venv/bin/python"
else
    PYTHON="${PYTHON:-python3}"
fi

echo "=== LMMS MCP Server - Test Suite ==="
echo "Using: $PYTHON"
echo ""

echo "--- Smoke Test ---"
"$PYTHON" test/smoke.py
echo ""

echo "--- Instrument Test ---"
"$PYTHON" test/instruments.py
echo ""

echo "--- Integration Test ---"
"$PYTHON" test/integration.py
echo ""

echo "--- Example: Create Beat ---"
"$PYTHON" examples/create_beat.py
echo ""

echo "=== All Tests Passed ==="
