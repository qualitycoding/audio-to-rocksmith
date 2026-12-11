# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""Independent re-implementation of the Wwise event-name hash (T-077, D-026 item 12).

Source: Rocksmith2014.NET SoundBankUtils.fs fnvHash (FNV-1, uint32) and
SoundBank.fs hierarchyEvent: eventID = fnvHash(sprintf "Play_%s" name), where the
string is lower-cased first (str.ToLowerInvariant()).
"""

from __future__ import annotations


def fnv_hash(s: str) -> int:
    """FNV-1 32-bit over the lower-cased string (SoundBankUtils.fs:7-9)."""
    h = 2166136261
    for ch in s.lower():
        h = ((h * 16777619) & 0xFFFFFFFF) ^ ord(ch)
    return h


def play_event_id(name: str) -> int:
    """HIRC event ID for "Play_<name>" (SoundBank.fs:239-240)."""
    return fnv_hash(f"Play_{name}")


def main_event_id(dlc_key: str) -> int:
    """Main bank event: Play_<DLCKey> (T-077)."""
    return play_event_id(dlc_key)


def preview_event_id(dlc_key: str) -> int:
    """Preview bank: SoundBank.fs sets isPreview when the bank name ends with
    "_Preview", and the event is formed from that same name: Play_<DLCKey>_Preview."""
    return play_event_id(f"{dlc_key}_Preview")
