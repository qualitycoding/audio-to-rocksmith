"""F# structural hash reproduction for ``Note.hash`` (S-021, D-016).

The oracle SNG files store ``hash note |> uint32`` computed by F# /
Rocksmith2014.NET (``XmlToSngNote.fs``: ``let inline private hashNote
(note: Note) = hash note |> uint32``).  To rebuild byte-identical SNGs the
Python port must reproduce that value exactly.

Algorithm (derived from FSharp.Core ``prim-types.fs`` ``HashCompare`` and the
F#-compiler-generated record ``GetHashCode``; verified empirically against
.NET FSI, including the real oracle note ``fix_bass`` level 0 note 0 = 432602854):

* record ``GetHashCode`` folds fields in REVERSE declaration order::

      h = 0x9E3779B9(-1640531527) + fieldHash + (h << 6) + (h >> 2)   (int32)

* per-field hashes:
    * enum            -> raw int32 value
    * int8 / sbyte    -> (v << 8) ^ v          (int32 arithmetic)
    * int16           -> (v << 16) ^ v         (int32 arithmetic)
    * int32 / uint32  -> raw int32
    * float32         -> IEEE-754 bit pattern as int32 (Single.GetHashCode)
    * nested record   -> recursive GetHashCode (same fold)
    * 'T[] (arrays)   -> GenericHashArbArray: acc = 0;
                         for i = min(len-1, 18) downto 0:
                             acc = (acc << 1) + elemHash + 631*i   (int32)
    * array elements  -> .NET primitive GetHashCode: int8/int16/int32 raw,
                         float32 bits, nested record recursive

Note: ``BendData32.GetHashCode`` (custom equality) is identity-based for
UsedCount > 0 and is NEVER used by the conversion (only ``Note.hash`` is
hashed), so it is not reproduced here.
"""

from __future__ import annotations

import struct

_K = -1640531527  # 0x9E3779B9 as int32
_MASK = 0xFFFFFFFF


def _i32(x: int) -> int:
    x &= _MASK
    return x - 0x100000000 if x >= 0x80000000 else x


def _combine(h: int, fhash: int) -> int:
    """F# record hash combine: K + f + (h<<6) + (h>>2) in int32."""
    return _i32(_K + fhash + _i32((h & _MASK) << 6) + (h >> 2))


def _hash_int8(v: int) -> int:
    return _i32(((v & 0xFF) << 8) ^ (v & 0xFF)) if 0 <= v <= 0xFF else _i32((v << 8) ^ v)


def _hash_int16(v: int) -> int:
    return _i32((v << 16) ^ v)


def _hash_int32(v: int) -> int:
    return _i32(v)


def _hash_float32_bits(bits: int) -> int:
    return _i32(bits)


def _hash_array(elements: list[int]) -> int:
    """GenericHashArbArray over already-computed element hashes."""
    acc = 0
    i = len(elements) - 1
    if i > 18:  # defaultHashNodes
        i = 18
    while i >= 0:
        acc = _i32(_i32((acc & _MASK) << 1) + elements[i] + 631 * i)
        i -= 1
    return acc


def _hash_bend(bend) -> int:
    """BendValue struct record {Time: float32; Step: float32}; reverse order."""
    h = 0
    h = _combine(h, _hash_float32_bits(_f32_bits(bend["step"])))
    h = _combine(h, _hash_float32_bits(_f32_bits(bend["time"])))
    return h


def _f32_bits(value: float) -> int:
    return struct.unpack("<i", struct.pack("<f", value))[0]


def _s16(v: int) -> int:
    """Interpret a uint16 storage value as F# int16."""
    return v - 0x10000 if v >= 0x8000 else v


def _s32(v: int) -> int:
    """Interpret a uint32 storage value as F# int32."""
    return v - 0x100000000 if v >= 0x80000000 else v


def hash_note(container: dict) -> int:
    """Reproduce ``hash note |> uint32`` for the vendored Note container.

    ``container`` uses the vendored ``_Song`` keys (uint16/uint32 storage for
    the signed F# fields).  Field fold order is the REVERSE of the F#
    declaration order in ``Rocksmith2014.SNG/Types/Note.fs``.
    """
    n = container
    h = 0
    # BendData: BendValue array (GenericHashArbArray, element = struct record)
    h = _combine(h, _hash_array([_hash_bend(b) for b in n["bends"]]))
    # MaxBend, Sustain
    h = _combine(h, _hash_float32_bits(_f32_bits(n["bend_time"])))
    h = _combine(h, _hash_float32_bits(_f32_bits(n["sustain"])))
    # Vibrato (int16)
    h = _combine(h, _hash_int16(n["vibrato"]))
    # Pluck, Slap, PickDirection, Tap, LeftHand (int8)
    for key in ("pluck", "slap", "pickDirection", "tap", "leftHand"):
        h = _combine(h, _hash_int8(n[key]))
    # SlideUnpitchTo, SlideTo (int8)
    h = _combine(h, _hash_int8(n["slideUnpitchTo"]))
    h = _combine(h, _hash_int8(n["slideTo"]))
    # ParentPrevNote, PrevIterNote, NextIterNote (int16)
    for key in ("parentPrevNote", "prevIterNote", "nextIterNote"):
        h = _combine(h, _hash_int16(_s16(n[key])))
    # FingerPrintId: int16 array (elements raw int16)
    h = _combine(h, _hash_array([_hash_int32(_s16(v)) for v in n["fingerPrintId"]]))
    # PhraseIterationId, PhraseId, ChordNotesId, ChordId (int32)
    for key in ("phraseIterationId", "phraseId", "chordNoteId", "chordId"):
        h = _combine(h, _hash_int32(_s32(n[key])))
    # AnchorWidth, AnchorFret, Fret, StringIndex (int8)
    for key in ("anchorWidth", "anchorFret", "fret", "string"):
        h = _combine(h, _hash_int8(n[key]))
    # Time (float32)
    h = _combine(h, _hash_float32_bits(_f32_bits(n["time"])))
    # Hash, Flags (uint32 raw)
    h = _combine(h, _hash_int32(n["hash"]))
    h = _combine(h, _hash_int32(n["flags"]))
    # Mask (enum raw int32)
    h = _combine(h, _hash_int32(_s32(n["mask"])))
    return h & _MASK
