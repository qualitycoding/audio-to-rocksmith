"""BS.1770 integrated loudness → Rocksmith song volume (D-019)."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import lfilter

_BLOCK_S = 0.400
_HOP_S = 0.100
_ABS_THRESHOLD = -70.0


def _k_weight(data: np.ndarray, rate: int) -> np.ndarray:
    """Apply the BS.1770 K-weighting filter for the input sample rate."""
    # Stage 1: +4 dB high shelf at 1.5 kHz (BS.1770-4 / pyloudnorm design).
    gain_db = 4.0
    shelf_fc = 1500.0
    shelf_q = 1.0 / math.sqrt(2.0)
    a = 10.0 ** (gain_db / 40.0)
    w0 = 2.0 * math.pi * shelf_fc / rate
    cos_w0 = math.cos(w0)
    sin_w0 = math.sin(w0)
    alpha = sin_w0 / (2.0 * shelf_q)
    sqrt_a = math.sqrt(a)
    b1 = np.array([
        a * ((a + 1.0) + (a - 1.0) * cos_w0 + 2.0 * sqrt_a * alpha),
        -2.0 * a * ((a - 1.0) + (a + 1.0) * cos_w0),
        a * ((a + 1.0) + (a - 1.0) * cos_w0 - 2.0 * sqrt_a * alpha),
    ])
    a1 = np.array([
        (a + 1.0) - (a - 1.0) * cos_w0 + 2.0 * sqrt_a * alpha,
        2.0 * ((a - 1.0) - (a + 1.0) * cos_w0),
        (a + 1.0) - (a - 1.0) * cos_w0 - 2.0 * sqrt_a * alpha,
    ])
    b1 /= a1[0]
    a1 /= a1[0]

    # Stage 2: high pass at 38 Hz, Q = 0.5.
    hp_fc = 38.0
    hp_q = 0.5
    w0 = 2.0 * math.pi * hp_fc / rate
    cos_w0 = math.cos(w0)
    alpha = math.sin(w0) / (2.0 * hp_q)
    b2 = np.array([(1.0 + cos_w0) / 2.0, -(1.0 + cos_w0), (1.0 + cos_w0) / 2.0])
    a2 = np.array([1.0 + alpha, -2.0 * cos_w0, 1.0 - alpha])
    b2 /= a2[0]
    a2 /= a2[0]

    out = lfilter(b1, a1, data, axis=0)
    out = lfilter(b2, a2, out, axis=0)
    return out


def _round_half_away_from_zero(value: float, digits: int = 1) -> float:
    quantum = 10.0 ** digits
    scaled = value * quantum
    rounded = math.floor(abs(scaled) + 0.5) / quantum
    return math.copysign(rounded, value)


def _integrated_loudness(pcm: np.ndarray, rate: int) -> float:
    """BS.1770 integrated loudness (LUFS); -inf is represented as 0.0 by callers."""
    if pcm.ndim == 1:
        pcm = pcm[:, None]
    if pcm.shape[0] < int(_BLOCK_S * rate):
        return 0.0

    weighted = _k_weight(pcm, rate)
    block = int(_BLOCK_S * rate)
    hop = int(_HOP_S * rate)
    powers = []
    for start in range(0, len(weighted) - block + 1, hop):
        segment = weighted[start : start + block]
        # Channel-weighted mean square (all BS.1770 channel weights are 1.0 here).
        powers.append(float(np.mean(segment * segment, axis=0).sum()))
    if not powers:
        return 0.0

    def loudness(indices: list[int]) -> float:
        return -0.691 + 10.0 * math.log10(sum(powers[i] for i in indices) / len(indices))

    absolute = [i for i, p in enumerate(powers) if p > 0.0 and -0.691 + 10.0 * math.log10(p) > _ABS_THRESHOLD]
    if not absolute:
        return 0.0
    lufs = loudness(absolute)
    relative_threshold = lufs - 10.0
    gated = [i for i in absolute if loudness([i]) > relative_threshold]
    if not gated:
        gated = absolute
    return loudness(gated)


def compute(wav: Path) -> float:
    """D-019/D-024 item 9: round_half_away_from_zero(-16 - L, 1)."""
    pcm, rate = sf.read(str(wav), always_2d=True)
    loudness = _integrated_loudness(np.asarray(pcm, dtype=np.float64), int(rate))
    if not math.isfinite(loudness):
        loudness = 0.0
    return _round_half_away_from_zero(-16.0 - loudness, 1)
