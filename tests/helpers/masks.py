# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""One shared mask list for T-051, T-071, T-074, T-078 (D-023 item 3, D-025 item 1).

Masks volatile/random package fields so deterministic content can be compared:
persistent/master/bank/sound/bus/action IDs, WEM fileID hash, aggregate-graph
UUID/LLID, showlight fog notes, LastConversionDateTime, line endings.
"""

from __future__ import annotations

import copy
import json
import re
import struct

# JSON/dict field names whose values are random or volatile (compared only for presence).
MASKED_FIELDS = {
    "PersistentID",
    "MasterID",
    "SoundBankID",
    "SoundID",
    "FileID",
    "BankID",
    "ParentBusID",
    "ActionID",
    "UUID",
    "LLID",
    "LastConversionDateTime",
    "lastConversionDateTime",
}

# Aggregate-graph placeholders keyed by (canonical, name) — applied as a transform.
_FOG_NOTE = re.compile(r'<showlight[^>]*fog="[^"]*"[^>]*/?>')
_LINE_ENDINGS = re.compile(rb"\r\n?")
# Aggregate-graph volatile identifiers (consistent with MASKED_FIELDS UUID/LLID;
# DEV-034b): <urn:uuid:...> subjects in tag/attribute text and llid attributes.
_GRAPH_UUID = re.compile(r"urn:uuid:[0-9a-fA-F-]{36}")
_GRAPH_LLID = re.compile(r'(aweb/1\.0/llid>\s*")[0-9a-fA-F-]{36}(")')

# Manifest fields typed float32 in Attributes.fs (D-023 item 7); compared after a
# float32 round-trip.
FLOAT32_FIELDS = {
    "DynamicVisualDensity",
    "NotesHard",
    "Score_PNV",
    "SongAverageTempo",
    "SongLength",
    "SongVolume",
    "PreviewVolume",
    "PreviewStartTime",
}


def strip_provenance(obj):
    """Return a deep copy with the provenance object removed (D-025 item 1)."""
    out = copy.deepcopy(obj)
    if isinstance(out, dict):
        out.pop("provenance", None)
    return out


def float32(value: float) -> float:
    """Round-trip a float through IEEE-754 binary32."""
    return struct.unpack("<f", struct.pack("<f", value))[0]


def mask_json_text(text: str) -> str:
    """Mask volatile string fields in JSON text (order-independent)."""
    obj = json.loads(text)
    _mask_obj(obj)
    return json.dumps(obj, sort_keys=True, indent=2)


def _mask_obj(obj) -> None:
    if isinstance(obj, dict):
        for key in list(obj):
            if key in MASKED_FIELDS:
                obj[key] = f"<{key}>"
            else:
                _mask_obj(obj[key])
    elif isinstance(obj, list):
        for item in obj:
            _mask_obj(item)


def mask_xml_bytes(data: bytes) -> bytes:
    """Normalise line endings and mask volatile XML attributes."""
    text = _LINE_ENDINGS.sub(b"\n", data).decode("utf-8", errors="replace")
    text = re.sub(r'(lastConversionDateTime=")[^"]*(")', r"\1<X>\2", text)
    text = _GRAPH_UUID.sub("urn:uuid:<UUID>", text)
    text = _GRAPH_LLID.sub(r'\1<LLID>\2', text)
    return _FOG_NOTE.sub("<showlight fog=\"<fog>\"/>", text).encode("utf-8")
