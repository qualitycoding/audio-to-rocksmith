"""a2rs.audio — stem loading (D-002, S-011).

Magic-byte validation first (T-002): only RIFF/WAVE, fLaC and OggS are
accepted; everything else — MP3, zip bytes with an audio extension, 0-byte
files — raises InputError before any decoder sees it. Decoding errors
(e.g. a truncated FLAC) are likewise mapped to InputError, as are silence,
> 20 min inputs, and stereo is folded to mono by the channel mean.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from a2rs.errors import InputError

_MAX_SECONDS = 20 * 60
_MAGIC = (b"RIFF", b"fLaC", b"OggS")


def load(path: Path, *, allow_silence: bool = False) -> tuple[np.ndarray, int]:
    """(path) -> (mono float32 audio, original sample rate); raises InputError (D-002).

    Event-replay packaging may intentionally pair a silent timing stem with a
    pre-rendered WEM; transcription keeps the normal silence rejection.
    """
    path = Path(path)
    try:
        head = path.open("rb").read(4)
    except OSError as exc:
        raise InputError(f"cannot read audio: {path}: {exc}") from exc
    if not any(head.startswith(m) for m in _MAGIC):
        raise InputError(f"unsupported or corrupt audio (magic bytes {head!r}): {path}")

    import soundfile as sf

    try:
        data, sr = sf.read(str(path), dtype="float32", always_2d=True)
    except Exception as exc:
        raise InputError(f"cannot decode audio: {path}: {exc}") from exc

    if data.shape[0] / sr > _MAX_SECONDS:
        raise InputError(f"audio longer than 20 min: {path}")
    mono = data.mean(axis=1)
    if not allow_silence and float(np.abs(mono).max()) < 1e-6:
        raise InputError(f"silent audio: {path}")
    return mono.astype(np.float32), int(sr)
