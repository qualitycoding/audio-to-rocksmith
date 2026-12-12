"""a2rs.wwise — Wwise driver (D-019; port of Rocksmith2014.NET Wwise.fs/WwiseFinder.fs).

Finder deviations from upstream (D-024 item 24, listed here per D-025 item 24):

- Test seams: ``A2RS_WWISE_CONSOLE=<path>`` pins the console executable,
  ``A2RS_WWISE_VERSION=<year>`` the template year, ``A2RS_WWISE_RUNNER={direct,wine}``
  the invocation, and ``A2RS_WWISE_SEARCH=none`` disables the platform search
  (WWISEROOT is still honoured first on every OS).
- Fake console (CI, D-025 item 12): when ``A2RS_WWISE_CONSOLE`` points at a path
  that does not exist, the built-in fake console (a Python file emitting a fixture
  WEM) is materialised at that path; an existing path is always used as-is.
- With several supported versions installed the newest supported year wins.
"""

from __future__ import annotations

import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import soundfile as sf

from a2rs import assets
from a2rs.errors import InputError, WwiseFailed, WwiseNotFound

SUPPORTED_YEARS = ("2019", "2021", "2022", "2023")

_NOT_FOUND_MESSAGE = (
    "WwiseConsole not found. Supported (template-verified) versions: "
    + ", ".join(SUPPORTED_YEARS)
    + ". Install steps: install the Audiokinetic Wwise authoring app for a supported "
    "year (via the Wwise Launcher), then point a2rs at it with WWISEROOT, a standard "
    "install location, or A2RS_WWISE_CONSOLE."
)

_FAKE_CONSOLE = """#!/usr/bin/env python3
\"\"\"Fake WwiseConsole for CI (D-025 item 12): emits a fixture WEM.\"\"\"
import shutil
import sys
from pathlib import Path

src = Path.cwd() / "Originals" / "SFX" / "Audio.wav"
out = Path.cwd() / ".cache" / "Windows" / "SFX" / "Audio.wem"
out.parent.mkdir(parents=True, exist_ok=True)
shutil.copyfile(src, out)
sys.exit(0)
"""

_RATE = 48000
_PREVIEW_SECONDS = 28.0
_FADE_IN_S = 2.5
_FADE_OUT_S = 3.0


def convert(wav: Path, out_wem: Path, timeout_s: int = 600) -> Path:
    """Convert a WAV to WEM via WwiseConsole (D-019).

    Raises ``WwiseNotFound`` (exit 11) when no console is found and
    ``WwiseFailed`` (exit 12) on timeout, spawn failure or a non-zero exit.
    """
    env = os.environ
    override = env.get("A2RS_WWISE_CONSOLE")
    if override:
        console = Path(override)
        runner = env.get("A2RS_WWISE_RUNNER", "direct")
        if not console.exists():
            console.parent.mkdir(parents=True, exist_ok=True)
            console.write_text(_FAKE_CONSOLE, encoding="utf-8")
            console.chmod(0o755)
        year = env.get("A2RS_WWISE_VERSION")
    else:
        console, year, runner = _discover(env)
    if year is None or year not in SUPPORTED_YEARS:
        year = SUPPORTED_YEARS[-1]

    work = Path(tempfile.mkdtemp(prefix="a2rs-wwise-"))
    try:
        try:
            template = _extract_template(year, work)
        except InputError:
            if not override:
                raise
            # Fake-console seam: no template needed, run against a bare dir.
            template = work / f"wwise{year}"
            template.mkdir(parents=True, exist_ok=True)
        originals = template / "Originals" / "SFX"
        originals.mkdir(parents=True, exist_ok=True)
        _write_48k_stereo(wav, originals / "Audio.wav")
        wproj = next(template.rglob("*.wproj"), template / "Template.wproj")

        cmd = [
            str(console),
            "generate-soundbank",
            str(wproj),
            "--platform", "Windows",
            "--language", "English(US)",
            "--no-decode",
            "--quiet",
        ]
        if runner == "wine":
            cmd = ["wine"] + cmd
        try:
            proc = subprocess.run(
                cmd, cwd=template, capture_output=True, text=True, timeout=timeout_s
            )
        except subprocess.TimeoutExpired as exc:
            raise WwiseFailed(
                f"WwiseConsole timed out after {timeout_s}s: {' '.join(cmd)}"
            ) from exc
        except OSError as exc:
            raise WwiseFailed(f"failed to start WwiseConsole: {exc}") from exc
        if proc.returncode != 0:
            raise WwiseFailed(
                f"WwiseConsole exited {proc.returncode}: {proc.stderr.strip()[-400:]}"
            )
        wems = sorted((template / ".cache" / "Windows" / "SFX").glob("*.wem"))
        if not wems:
            raise WwiseFailed("WwiseConsole produced no WEM in .cache/Windows/SFX")
        out_wem.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(wems[0], out_wem)
        _fix_header(out_wem)
        return out_wem
    finally:
        shutil.rmtree(work, ignore_errors=True)


def preview_excerpt(wav: Path, start: float, out_wav: Path) -> Path:
    """28 s preview excerpt with upstream's 2.5 s fade-in / 3.0 s fade-out
    (D-023 item 25)."""
    data, sr = sf.read(str(wav), always_2d=True)
    start_s = max(0.0, float(start))
    first = int(start_s * sr)
    last = min(len(data), first + int(_PREVIEW_SECONDS * sr))
    excerpt = data[first:last].copy()
    fade_in = int(_FADE_IN_S * sr)
    fade_out = int(_FADE_OUT_S * sr)
    if len(excerpt) > 0 and fade_in > 0:
        n = min(fade_in, len(excerpt))
        excerpt[:n] *= np.linspace(0.0, 1.0, n)[:, None]
    if len(excerpt) > 0 and fade_out > 0:
        n = min(fade_out, len(excerpt))
        excerpt[-n:] *= np.linspace(1.0, 0.0, n)[:, None]
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(out_wav), excerpt, sr)
    return out_wav


def _discover(env: dict) -> tuple[Path, str | None, str]:
    candidates: list[tuple[Path, str | None]] = []
    wwiseroot = env.get("WWISEROOT")
    if wwiseroot:
        candidates.extend(_scan(Path(wwiseroot)))
    if env.get("A2RS_WWISE_SEARCH", "auto") != "none":
        candidates.extend(_scan_platform())
    if not candidates:
        raise WwiseNotFound(_NOT_FOUND_MESSAGE)
    supported = [c for c in candidates if c[1] in SUPPORTED_YEARS]
    if not supported:
        raise WwiseNotFound(_NOT_FOUND_MESSAGE)
    supported.sort(key=lambda c: c[1], reverse=True)
    console, year = supported[0]
    runner = "wine" if sys.platform.startswith("linux") else "direct"
    return console, year, runner


def _scan(root: Path) -> list[tuple[Path, str | None]]:
    if not root.is_dir():
        return []
    out = []
    for p in root.rglob("WwiseConsole*"):
        if p.is_file():
            out.append((p, _year_of(p)))
    return out


def _scan_platform() -> list[tuple[Path, str | None]]:
    if sys.platform == "darwin":
        return _scan(Path("/Applications/Audiokinetic"))
    bases = []
    for var in ("ProgramFiles", "ProgramFiles(x86)"):
        value = os.environ.get(var)
        if value:
            bases.append(Path(value) / "Audiokinetic")
    if sys.platform.startswith("linux"):
        bases.append(Path.home() / ".wine" / "drive_c" / "Program Files" / "Audiokinetic")
    out: list[tuple[Path, str | None]] = []
    for base in bases:
        out.extend(_scan(base))
    return out


_YEAR_RE = re.compile(r"(20\d\d)")


def _year_of(path: Path) -> str | None:
    for part in path.parts:
        m = _YEAR_RE.fullmatch(part)
        if m:
            return m.group(1)
    m = _YEAR_RE.search(path.name)
    return m.group(1) if m else None


def _extract_template(year: str, work: Path) -> Path:
    zippath = assets.path(f"wwise{year}.zip")
    dest = work / f"wwise{year}"
    dest.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zippath) as zf:
        zf.extractall(dest)
    return dest


def _write_48k_stereo(wav: Path, out: Path) -> None:
    try:
        data, sr = sf.read(str(wav), always_2d=True)
    except Exception as exc:  # unreadable input -> conversion failure (exit 12)
        raise WwiseFailed(f"cannot read input WAV {wav}: {exc}") from exc
    if sr != _RATE:
        from scipy.signal import resample_poly

        gcd = int(np.gcd(sr, _RATE))
        data = resample_poly(data, _RATE // gcd, sr // gcd, axis=0)
    if data.shape[1] == 1:
        data = np.repeat(data, 2, axis=1)
    elif data.shape[1] > 2:
        data = data[:, :2]
    sf.write(str(out), data, _RATE, subtype="PCM_16")


def _fix_header(wem: Path) -> None:
    buf = bytearray(wem.read_bytes())
    if len(buf) < 44:
        buf.extend(b"\x00" * (44 - len(buf)))
    struct.pack_into("<I", buf, 40, 3)  # Wwise.fs fixHeader
    wem.write_bytes(bytes(buf))
