"""Instrument and sample catalog for LMMS.

Provides metadata about available instruments, presets, and samples.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass
class InstrumentInfo:
    """Information about an LMMS instrument."""
    name: str
    display_name: str
    category: str
    description: str
    params: dict[str, str]  # Common parameters


@dataclass
class SampleInfo:
    """Information about an audio sample."""
    name: str
    path: str
    category: str
    format: str


# Built-in instruments
INSTRUMENTS = {
    "tripleoscillator": InstrumentInfo(
        name="tripleoscillator",
        display_name="Triple Oscillator",
        category="synthesizer",
        description="3-oscillator synthesizer with filters and effects",
        params={
            "wavetype0": "0=sine, 1=saw, 2=square, 3=triangle",
            "wavetype1": "0=sine, 1=saw, 2=square, 3=triangle",
            "wavetype2": "0=sine, 1=saw, 2=square, 3=triangle",
            "vol0": "0-200",
            "vol1": "0-200",
            "vol2": "0-200",
            "coarse0": "-48 to 48 (semitones)",
            "coarse1": "-48 to 48",
            "coarse2": "-48 to 48",
            "finel0": "-1000 to 1000 (cents)",
            "finel1": "-1000 to 1000",
            "finel2": "-1000 to 1000",
        }
    ),
    "audiofileprocessor": InstrumentInfo(
        name="audiofileprocessor",
        display_name="Audio File Processor",
        category="sampler",
        description="Sample playback instrument",
        params={
            "src": "Path to audio file",
            "amp": "0-200 (amplitude)",
            "looped": "0 or 1",
            "reversed": "0 or 1",
            "interp": "0=none, 1=linear, 2=cubic",
        }
    ),
    "opulenz": InstrumentInfo(
        name="OpulenZ",
        display_name="OpulenZ FM Synth",
        category="synthesizer",
        description="FM synthesizer with multiple presets",
        params={}
    ),
    "sid": InstrumentInfo(
        name="SID",
        display_name="SID Chip",
        category="synthesizer",
        description="Commodore 64 SID chip emulation",
        params={}
    ),
    "zynaddsubfx": InstrumentInfo(
        name="ZynAddSubFX",
        display_name="ZynAddSubFX",
        category="synthesizer",
        description="Advanced additive/subtractive synthesizer",
        params={}
    ),
}


# Drum sample paths
DRUM_KITS = {
    "tr808": {
        "display_name": "Roland TR-808",
        "path": "/usr/share/lmms/samples/drumsynth/tr808",
        "samples": {
            "Kick": "Kick.ds",
            "Snare": "Snare.ds",
            "Clave": "Clave.ds",
            "Rimshot": "Rimshot.ds",
            "Cowbell": "Cowbell.ds",
            "Handclap": "Handclap.ds",
            "Hat_c": "Hat_c.ds",
            "Hat_o": "Hat_o.ds",
        }
    },
    "tr909": {
        "display_name": "Roland TR-909",
        "path": "/usr/share/lmms/samples/drumsynth/tr909",
        "samples": {}
    },
    "cr78": {
        "display_name": "Roland CR-78",
        "path": "/usr/share/lmms/samples/drumsynth/cr78",
        "samples": {
            "Kick": "Kick.ds",
            "Snare": "Snare.ds",
            "Clave": "Clave.ds",
            "Cymbal": "Cymbal.ds",
            "Hihat": "Hihat.ds",
        }
    },
}


# Audio sample categories
SAMPLE_CATEGORIES = {
    "latin": "/usr/share/lmms/samples/latin",
    "instruments": "/usr/share/lmms/samples/instruments",
    "stringsnpads": "/usr/share/lmms/samples/stringsnpads",
    "shapes": "/usr/share/lmms/samples/shapes",
    "beats": "/usr/share/lmms/samples/beats",
    "basses": "/usr/share/lmms/samples/basses",
}


def get_instrument(name: str) -> InstrumentInfo | None:
    """Get instrument information by name."""
    return INSTRUMENTS.get(name)


def list_instruments() -> list[dict]:
    """List all available instruments."""
    return [
        {
            "name": inst.name,
            "display_name": inst.display_name,
            "category": inst.category,
            "description": inst.description,
        }
        for inst in INSTRUMENTS.values()
    ]


def list_drum_kits() -> list[dict]:
    """List available drum kits."""
    return [
        {
            "name": kit_name,
            "display_name": kit["display_name"],
            "path": kit["path"],
            "samples": list(kit["samples"].keys()),
        }
        for kit_name, kit in DRUM_KITS.items()
        if Path(kit["path"]).exists()
    ]


def get_drum_sample_path(kit_name: str, sample_name: str) -> str | None:
    """Get the full path to a drum sample."""
    kit = DRUM_KITS.get(kit_name)
    if not kit:
        return None

    sample_file = kit["samples"].get(sample_name)
    if not sample_file:
        return None

    sample_path = Path(kit["path"]) / sample_file
    if sample_path.exists():
        return str(sample_path)

    return None


def list_samples(category: str | None = None) -> list[dict]:
    """List available audio samples."""
    samples = []

    if category:
        categories = {category: SAMPLE_CATEGORIES.get(category)}
    else:
        categories = SAMPLE_CATEGORIES

    for cat_name, cat_path in categories.items():
        if not cat_path:
            continue

        path = Path(cat_path)
        if not path.exists():
            continue

        for sample_file in path.glob("*.ogg"):
            samples.append({
                "name": sample_file.stem,
                "path": str(sample_file),
                "category": cat_name,
                "format": "ogg",
            })

        for sample_file in path.glob("*.ds"):
            samples.append({
                "name": sample_file.stem,
                "path": str(sample_file),
                "category": cat_name,
                "format": "ds",
            })

    return samples
