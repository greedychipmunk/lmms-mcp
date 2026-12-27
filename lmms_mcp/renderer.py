"""Renderer for LMMS projects.

Wraps the LMMS command-line renderer to export projects as audio files.
"""

from __future__ import annotations

import subprocess
import shutil
from pathlib import Path
from typing import Optional


def find_lmms_executable() -> Optional[str]:
    """Find the LMMS executable on the system."""
    # Check common locations
    candidates = [
        "/usr/bin/lmms",
        "/usr/local/bin/lmms",
        shutil.which("lmms"),
    ]
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            return candidate
    return None


def render_project(
    project_path: str | Path,
    output_path: str | Path | None = None,
    start_bar: int = 1,
    end_bar: Optional[int] = None,
) -> dict:
    """Render an LMMS project to audio using the LMMS command-line renderer.

    Args:
        project_path: Path to the .mmp project file
        output_path: Output audio file path (default: same as project with .wav extension)
        start_bar: Starting bar for render (1-indexed)
        end_bar: Ending bar for render (1-indexed, None = end of project)

    Returns:
        Dictionary with render status and output path
    """
    project_path = Path(project_path)
    if not project_path.exists():
        return {
            "success": False,
            "error": f"Project file not found: {project_path}",
        }

    lmms = find_lmms_executable()
    if not lmms:
        return {
            "success": False,
            "error": "LMMS executable not found. Install LMMS to enable rendering.",
        }

    if output_path is None:
        output_path = project_path.with_suffix(".wav")
    output_path = Path(output_path)

    # Build render command
    cmd = [
        lmms,
        "-r",  # render mode
        str(project_path),
        "-o", str(output_path),
    ]

    # Note: LMMS CLI doesn't support start/end bar directly
    # It renders the entire timeline or uses project settings

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300,  # 5 minute timeout
        )

        if result.returncode == 0 and output_path.exists():
            return {
                "success": True,
                "output_path": str(output_path),
                "stdout": result.stdout,
                "stderr": result.stderr,
            }
        else:
            return {
                "success": False,
                "error": f"LMMS render failed (exit code {result.returncode})",
                "stdout": result.stdout,
                "stderr": result.stderr,
            }

    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "error": "Render timed out after 5 minutes",
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Render error: {str(e)}",
        }
