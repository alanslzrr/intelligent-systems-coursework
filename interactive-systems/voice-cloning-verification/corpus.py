"""Where the audio lives. Nothing under recordings/, impostors/ or clones/ is versioned."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RECORDINGS, IMPOSTORS, CLONES = HERE / "recordings", HERE / "impostors", HERE / "clones"
CONDITIONS = ("quiet", "street")
FORMATS = (".wav", ".opus", ".m4a", ".mp3", ".ogg", ".flac")


def phrases() -> dict[str, str]:
    """Text of each test phrase by identifier."""
    return json.loads((HERE / "phrases.json").read_text(encoding="utf-8"))


def recording(folder: str, name: str) -> Path:
    """A recording in any accepted format, for example recordings/references/quiet.opus."""
    for extension in FORMATS:
        path = RECORDINGS / folder / f"{name}{extension}"
        if path.exists():
            return path
    raise SystemExit(f"Missing recording: recordings/{folder}/{name} ({', '.join(FORMATS)})")


def recordings(folder: str) -> list[Path]:
    paths = sorted(p for p in (RECORDINGS / folder).glob("*") if p.suffix in FORMATS)
    if not paths:
        raise SystemExit(f"No recordings in recordings/{folder}")
    return paths


def load_audio(path: Path, rate: int = 16_000) -> np.ndarray:
    """Mono samples in [-1, 1] at the rate that the models expect, decoded by ffmpeg."""
    command = ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(rate), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(command, check=True, capture_output=True).stdout, dtype=np.float32)
