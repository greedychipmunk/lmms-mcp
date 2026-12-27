#!/bin/bash
# Run all tests for lmms-mcp

set -e

echo "=== LMMS MCP Server - Test Suite ==="
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found"
    exit 1
fi

# Check venv
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found. Run setup first."
    exit 1
fi

PYTHON=".venv/bin/python"

echo "Running tests..."
echo ""

# Smoke test
echo "--- Smoke Test ---"
$PYTHON test/smoke.py
echo ""

# Instrument test
echo "--- Instrument Test ---"
$PYTHON test/instruments.py
echo ""

# Integration test
echo "--- Integration Test ---"
$PYTHON test/integration.py
echo ""

# Example
echo "--- Example: Create Beat ---"
$PYTHON examples/create_beat.py
echo ""

echo "=== All Tests Passed ==="
