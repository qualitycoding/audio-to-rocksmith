"""a2rs.meta — metadata sanitising and the DLC key rule (D-010a, D-023 item 22)."""

from __future__ import annotations

import hashlib
import re
import unicodedata

from a2rs.errors import InputError

_KEY_RE = re.compile(r"[A-Za-z0-9]{5,30}")


def sanitise(s: str) -> str:
    """D-023 item 22: strip path separators and control characters, collapse ".."."""
    out = []
    for ch in s:
        if ch in "/\\" or unicodedata.category(ch) == "Cc":
            out.append(" ")
        else:
            out.append(ch)
    return re.sub(r"\.{2,}", "", "".join(out)).strip()


def _alnum_prefix(s: str, n: int) -> str:
    folded = unicodedata.normalize("NFKD", s)
    ascii_only = "".join(c for c in folded if c.isascii() and c.isalnum())
    return (ascii_only.upper()[:n]).ljust(n, "X")


def dlc_key(artist: str, title: str, audio_sha256: str, override: str | None = None) -> str:
    """D-010a / D-028 item 22: A2R + alnum(artist)[:5] + alnum(title)[:5] + 8 hex
    of the audio SHA-256; length 5-30, [A-Za-z0-9]. --dlc-key overrides (E013)."""
    if override is not None:
        if not _KEY_RE.fullmatch(override):
            raise InputError(f"E013: bad --dlc-key {override!r}")
        return override
    digest = hashlib.sha256(b"").hexdigest() if not audio_sha256 else audio_sha256
    try:
        int(digest[:8], 16)
    except ValueError as exc:
        raise InputError("audio_sha256 must be hex") from exc
    return "A2R" + _alnum_prefix(artist, 5) + _alnum_prefix(title, 5) + digest[:8]
