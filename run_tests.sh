#!/bin/bash
# Run all tests for lmms-mcp
#
# Prefers uv (creates/syncs the project environment from the committed
# uv.lock automatically); falls back to a .venv in the repo root, then to
# python3 on PATH.

set -e

cd "$(dirname "$0")"

if command -v uv >/dev/null 2>&1; then
    PY=(uv run python)
elif [ -x ".venv/bin/python" ]; then
    PY=(.venv/bin/python)
else
    PY=("${PYTHON:-python3}")
fi

echo "=== LMMS MCP Server - Test Suite ==="
echo "Using: ${PY[*]}"
echo ""

echo "--- Smoke Test ---"
"${PY[@]}" test/smoke.py
echo ""

echo "--- Instrument Test ---"
"${PY[@]}" test/instruments.py
echo ""

echo "--- Integration Test ---"
"${PY[@]}" test/integration.py
echo ""

echo "--- Example: Create Beat ---"
"${PY[@]}" examples/create_beat.py
echo ""

echo "=== All Tests Passed ==="