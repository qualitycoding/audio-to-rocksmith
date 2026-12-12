"""a2rs.package.bnk — Wwise soundbank writer (S-022, D-010/D-020).

Python port of Rocksmith2014.NET ``SoundBank.generate`` producing byte-identical
BKHD/DIDX/DATA/HIRC/STID chunks for the a2rs two-bank package layout.

Layout notes (verified against the oracle BNKs):

* BKHD: version 91, soundbank id, language 0, feedback 0, three zero int32
  padding (PC/Mac header padding size 3) -> 28-byte payload.
* DIDX: one 12-byte record (file id, offset 0, data length).
* DATA: first 51200 (main) / 72000 (preview) bytes of the WEM stream.
* HIRC: four objects — sound (2), actor mixer (7, fixed id 650605636),
  action (3), event (4, FNV-1 32-bit of ``Play_<name>``).
* STID: type 1, count 1, soundbank id, one-byte name length, ``Song_<name>``.

ID policy: ``BnkIds`` carries the oracle-injected ids.  The a2rs ``parent_bus_id``
is the shared HIRC type-7 actor-mixer/parent-bus id (DEV-023: shared between the
main and preview banks).  The F# writer draws an additional *internal* sound
parent-bus id from a global RNG; in a2rs that field is also taken from
``ids.parent_bus_id`` so a run is fully determined by ``ids`` (T-066 fresh-ids
case requires only that fresh ids change the output at id positions).
"""

from __future__ import annotations

import struct
from pathlib import Path

from a2rs.types import BnkIds

_ACTOR_MIXER_ID = 650605636
_ACTOR_PARENT_BUS_ID = 2616261673
_ACTOR_UNK2 = 65792
_PLUGIN_ID = 262145
_STREAM_TYPE = 2  # streamed, zero latency
_DATA_LENGTH_MAIN = 51200
_DATA_LENGTH_PREVIEW = 72000
_PREVIEW_UNK_ID = 4178100890


def fnv_hash(text: str) -> int:
    """FNV-1 32-bit over the lower-cased string (SoundBankUtils.fnvHash)."""
    h = 2166136261
    for ch in text.lower():
        h = ((h * 16777619) & 0xFFFFFFFF) ^ ord(ch)
    return h


def _chunk(magic: bytes, payload: bytes) -> bytes:
    return magic + struct.pack("<I", len(payload)) + payload


def _header(soundbank_id: int) -> bytes:
    return struct.pack(
        "<IIIII", 91, soundbank_id & 0xFFFFFFFF, 0, 0, 0
    ) + struct.pack("<II", 0, 0)


def _data_index(file_id: int, data_length: int) -> bytes:
    return struct.pack("<III", file_id & 0xFFFFFFFF, 0, data_length)


def _hierarchy_sound(
    sound_id: int,
    file_id: int,
    parent_bus_id: int,
    mixer_id: int,
    volume: float,
    is_preview: bool,
) -> bytes:
    body = struct.pack("<IIII", _PLUGIN_ID, _STREAM_TYPE,
                       file_id & 0xFFFFFFFF, file_id & 0xFFFFFFFF)
    body += b"\x00\x00\x00"  # languageSpecific, overrideParent, numFX
    body += struct.pack(
        "<IIIIBBBB",
        parent_bus_id & 0xFFFFFFFF,
        65536,
        _PREVIEW_UNK_ID if is_preview else 0,
        mixer_id & 0xFFFFFFFF,
        0,  # priorityOverrideParent
        0,  # priorityApplyDist
        0,  # overrideMidi
        3,  # numParam
    )
    body += struct.pack("<BBB", 0, 46, 47)  # Volume / 46 / 47
    body += struct.pack("<fII", float(volume), 1, 3)
    body += struct.pack(
        "<BBBBBBBBBhBBBBi",
        0,  # numRange
        0,  # positionOverride
        0,  # overrideGameAux
        0,  # useGameAux
        0,  # overrideUserAux
        0,  # hasAux
        1,  # virtualQueueBehaviour (play from elapsed time)
        1 if is_preview else 0,  # killNewest
        0,  # useVirtualBehaviour
        1 if is_preview else 0,  # maxNumInstance
        0,  # isGlobalLimit
        0,  # belowThresholdBehaviour
        1 if is_preview else 0,  # isMaxNumInstOverrideParent
        0,  # isVirtualVoiceOptOverrideParent
        0,  # stateGroupList
    )
    body += struct.pack("<hi", 0, 0)  # rtpcList, feedbackBus
    return struct.pack("<I", sound_id & 0xFFFFFFFF) + body


def _hierarchy_actor_mixer(mixer_id: int, sound_id: int) -> bytes:
    body = struct.pack("<BB", 0, 0)  # overrideParent, numFX
    body += struct.pack(
        "<IIII",
        _ACTOR_PARENT_BUS_ID,
        0,
        0,
        _ACTOR_UNK2,
    )
    body += struct.pack("<BBBB", 0, 0, 0, 0)  # priorityOverride/Apply, numParam, numRange
    body += struct.pack("<BBBBBBBB", 0, 0, 0, 0, 0, 0, 0, 0)  # position..useVirtual
    body += struct.pack("<h", 0)  # maxNumInstance
    body += struct.pack("<BBBB", 0, 0, 0, 0)  # isGlobal..isVirtualVoiceOptOverrideParent
    body += struct.pack("<i", 0)  # stateGroupList
    body += struct.pack("<hi", 0, 1)  # rtpcList, numChild
    body += struct.pack("<I", sound_id & 0xFFFFFFFF)
    return struct.pack("<I", mixer_id & 0xFFFFFFFF) + body


def _hierarchy_action(action_id: int, sound_id: int, bank_id: int) -> bytes:
    body = struct.pack("<BB", 3, 4)  # scope = game object, type = play
    body += struct.pack("<iBBBBI", sound_id & 0xFFFFFFFF, 0, 0, 0, 4,
                        bank_id & 0xFFFFFFFF)
    return struct.pack("<I", action_id & 0xFFFFFFFF) + body


def _hierarchy_event(action_id: int, name: str) -> bytes:
    body = struct.pack("<II", 1, action_id & 0xFFFFFFFF)
    return struct.pack("<I", fnv_hash(f"Play_{name}")) + body


def _hirc(ids, name: str, volume: float, is_preview: bool) -> bytes:
    sound = _hierarchy_sound(ids.sound_id, ids.file_id, ids.parent_bus_id,
                             _ACTOR_MIXER_ID, volume, is_preview)
    actor = _hierarchy_actor_mixer(_ACTOR_MIXER_ID, ids.sound_id)
    action = _hierarchy_action(ids.action_id, ids.sound_id, ids.soundbank_id)
    event = _hierarchy_event(ids.action_id, name)
    payload = struct.pack("<I", 4)
    for type_id, obj in ((2, sound), (7, actor), (3, action), (4, event)):
        payload += struct.pack("<BI", type_id, len(obj)) + obj
    return payload


def _string_id(soundbank_id: int, name: str) -> bytes:
    encoded = f"Song_{name}".encode("ascii")
    return struct.pack("<IIIB", 1, 1, soundbank_id & 0xFFFFFFFF, len(encoded)) + encoded


def write(project, ids: BnkIds, which: str) -> bytes:
    """Write the main or preview soundbank for ``project`` with injected ``ids``."""
    if which == "main":
        bank_ids = ids.main
        name = project.meta.dlc_key
        data_length = _DATA_LENGTH_MAIN
        volume = project.volume_main
        wem = Path(project.wem_main)
    elif which == "preview":
        bank_ids = ids.preview
        name = f"{project.meta.dlc_key}_Preview"
        data_length = _DATA_LENGTH_PREVIEW
        volume = project.volume_preview
        wem = Path(project.wem_preview)
    else:
        raise ValueError(f"which must be 'main' or 'preview', got {which!r}")

    data = wem.read_bytes()[:data_length]
    return b"".join([
        _chunk(b"BKHD", _header(bank_ids.soundbank_id)),
        _chunk(b"DIDX", _data_index(bank_ids.file_id, data_length)),
        _chunk(b"DATA", data),
        _chunk(b"HIRC", _hirc(bank_ids, name, volume, which == "preview")),
        _chunk(b"STID", _string_id(bank_ids.soundbank_id, name)),
    ])
