from construct import (
    Float32l,
    Float64l,
    If,
    Int8sl,
    Int16sl,
    Int16ul,
    Int32sl,
    Int32ul,
    PaddedString,
    Padding,
    PrefixedArray,
    Struct,
    len_,
    this,
)


def array(subcon):
    return PrefixedArray(Int32ul, subcon)


Bend = Struct("time" / Float32l, "step" / Float32l, Padding(3), "UNK" / Int8sl)

Beat = Struct(
    "time" / Float32l,
    "measure" / Int16ul,
    "beat" / Int16ul,
    "phraseIteration" / Int32ul,
    "mask" / Int32ul,
)

Phrase = Struct(
    "solo" / Int8sl,
    "disparity" / Int8sl,
    "ignore" / Int8sl,
    Padding(1),
    "maxDifficulty" / Int32ul,
    "phraseIterationLinks" / Int32ul,
    "name" / PaddedString(32, encoding="utf8"),
)

ChordTemplate = Struct(
    "mask" / Int32ul,
    "frets" / Int8sl[6],
    "fingers" / Int8sl[6],
    "notes" / Int32sl[6],
    "name" / PaddedString(32, encoding="utf8"),
)

ChordNote = Struct(
    "mask" / Int32ul[6],
    "bends" / Struct("bendValues" / Bend[32], "count" / Int32ul)[6],
    "slideTo" / Int8sl[6],
    "slideUnpitchTo" / Int8sl[6],
    "vibrato" / Int16sl[6],
)

Vocal = Struct(
    "time" / Float32l,
    "note" / Int32sl,
    "length" / Float32l,
    "lyrics" / PaddedString(48, encoding="utf8"),
)

Texture = Struct(
    "fontpath" / PaddedString(128, encoding="ascii"),
    "fontpathLength" / Int32ul,
    Padding(4),
    "width" / Int32ul,
    "height" / Int32ul,
)

BoundingBox = Struct("y0" / Float32l, "x0" / Float32l, "y1" / Float32l, "x1" / Float32l)

SymbolDef = Struct(
    "name" / PaddedString(12, encoding="utf8"),
    "outerRect" / BoundingBox,
    "innerRect" / BoundingBox,
)

Symbols = Struct(
    "header" / array(Int32sl[8]),
    "texture" / array(Texture),
    "definition" / array(SymbolDef),
)

PhraseIteration = Struct(
    "phraseId" / Int32ul,
    "time" / Float32l,
    "endTime" / Float32l,
    "difficulty" / Int32ul[3],
)

PhraseExtraInfo = Struct(
    "phraseId" / Int32ul,
    "difficulty" / Int32ul,
    "empty" / Int32ul,
    "levelJump" / Int8sl,
    "redundant" / Int16sl,
    Padding(1),
)

LinkedDiff = Struct("levelBreak" / Int32sl, "nld_phrase" / array(Int32ul))

Action = Struct("time" / Float32l, "name" / PaddedString(256, encoding="ascii"))

Event = Struct("time" / Float32l, "name" / PaddedString(256, encoding="ascii"))

Tone = Struct("time" / Float32l, "id" / Int32ul)

DNA = Struct("time" / Float32l, "id" / Int32ul)

Section = Struct(
    "name" / PaddedString(32, encoding="utf8"),
    "number" / Int32ul,
    "startTime" / Float32l,
    "endTime" / Float32l,
    "startPhraseIterationId" / Int32ul,
    "endPhraseIterationId" / Int32ul,
    "stringMask" / Int8sl[36],
)

Anchor = Struct(
    "time" / Float32l,
    "endTime" / Float32l,
    "UNK_time" / Float32l,
    "UNK_time2" / Float32l,
    "fret" / Int32sl,
    "width" / Int32sl,
    "phraseIterationId" / Int32ul,
)

AnchorExtension = Struct("time" / Float32l, "fret" / Int8sl, Padding(7))

FingerPrint = Struct(
    "chordId" / Int32ul,
    "startTime" / Float32l,
    "endTime" / Float32l,
    "UNK_startTime" / Float32l,
    "UNK_endTime" / Float32l,
)

Note = Struct(
    "mask" / Int32ul,
    "flags" / Int32ul,
    "hash" / Int32ul,
    "time" / Float32l,
    "string" / Int8sl,
    "fret" / Int8sl,
    "anchorFret" / Int8sl,
    "anchorWidth" / Int8sl,
    "chordId" / Int32ul,
    "chordNoteId" / Int32ul,
    "phraseId" / Int32ul,
    "phraseIterationId" / Int32ul,
    "fingerPrintId" / Int16ul[2],
    "nextIterNote" / Int16ul,
    "prevIterNote" / Int16ul,
    "parentPrevNote" / Int16ul,
    "slideTo" / Int8sl,
    "slideUnpitchTo" / Int8sl,
    "leftHand" / Int8sl,
    "tap" / Int8sl,
    "pickDirection" / Int8sl,
    "slap" / Int8sl,
    "pluck" / Int8sl,
    "vibrato" / Int16sl,
    "sustain" / Float32l,
    "bend_time" / Float32l,
    "bends" / array(Bend),
)

Level = Struct(
    "difficulty" / Int32ul,
    "anchors" / array(Anchor),
    "anchor_extensions" / array(AnchorExtension),
    "fingerprints" / array(FingerPrint)[2],
    "notes" / array(Note),
    "averageNotesPerIter" / array(Float32l),
    "notesInIterCountNoIgnored" / array(Int32ul),
    "notesInIterCount" / array(Int32ul),
)

Metadata = Struct(
    "maxScores" / Float64l,
    "maxNotes" / Float64l,
    "maxNotesNoIgnored" / Float64l,
    "pointsPerNote" / Float64l,
    "firstBeatLength" / Float32l,
    "startTime" / Float32l,
    "capo" / Int8sl,
    "lastConversionDateTime" / PaddedString(32, encoding="ascii"),
    "part" / Int16sl,
    "songLength" / Float32l,
    "tuning" / array(Int16sl),
    "firstNoteTime" / Float32l,
    "firstNoteTime2" / Float32l,
    "maxDifficulty" / Int32sl,
)

_Song = Struct(
    "beats" / array(Beat),
    "phrases" / array(Phrase),
    "chordTemplates" / array(ChordTemplate),
    "chordNotes" / array(ChordNote),
    "vocals" / array(Vocal),
    "symbols" / If(len_(this.vocals) > 0, Symbols),
    "phraseIterations" / array(PhraseIteration),
    "phraseExtraInfos" / array(PhraseExtraInfo),
    "newLinkedDiffs" / array(LinkedDiff),
    "actions" / array(Action),
    "events" / array(Event),
    "tones" / array(Tone),
    "dna" / array(DNA),
    "sections" / array(Section),
    "levels" / array(Level),
    "metadata" / Metadata,
)


# ---------------------------------------------------------------------------
# a2rs wrapper (D-003, T-065): transparent SNG decryption/encryption so that
# `Song.parse(raw_file_bytes)` -> `Song.build(song)` round-trips the ORIGINAL
# file bytes.  Encrypted files carry the (74, 3) magic header; the key is
# found by trial (WIN then MAC), verified by the zlib length check inside
# decrypt.  The original IV, header, key and 56-byte trailer are carried in
# the Container under "_a2rs_enc" and reused verbatim on build.
# ---------------------------------------------------------------------------

import zlib as _zlib

from construct import Int32ul as _Int32ul
from cryptography.hazmat.primitives.ciphers import Cipher as _Cipher, algorithms as _algorithms
from cryptography.hazmat.primitives.ciphers.modes import CTR as _CTR

from .crypto import MAC_KEY, WIN_KEY

_MAGIC = _Int32ul.build(74) + _Int32ul.build(3)
_TRAILER_LEN = 56


def _decrypt_with(key: bytes, iv: bytes, data: bytes) -> bytes:
    d = _Cipher(_algorithms.AES(key), _CTR(iv)).decryptor()
    decrypted = d.update(data) + d.finalize()
    length, payload = decrypted[:4], decrypted[4:]
    plain = _zlib.decompress(payload)
    assert len(plain) == _Int32ul.parse(length)
    return plain


def _strip_io(obj):
    """Recursively remove the construct-internal '_io' stream reference.

    Parsed Containers carry a BytesIO under '_io' that breaks plain dict
    equality (e.g. the T-067 metadata comparison); it is not part of the SNG
    data and is never needed after parsing.
    """
    if isinstance(obj, dict):
        obj.pop("_io", None)
        for v in obj.values():
            _strip_io(v)
    elif isinstance(obj, list):
        for v in obj:
            _strip_io(v)
    return obj


class Song:
    """Drop-in facade over the vendored construct `_Song` struct (T-065)."""

    @staticmethod
    def parse(data) -> object:
        data = bytes(data)
        if data[:8] == _MAGIC:
            iv, body = data[8:24], data[24:-_TRAILER_LEN]
            for key in (WIN_KEY, MAC_KEY):
                try:
                    plain = _decrypt_with(key, iv, data[24:])
                    break
                except Exception:
                    continue
            else:
                raise ValueError("SNG: encrypted header but neither WIN nor MAC key verifies")
            song = _strip_io(_Song.parse(plain))
            song["_a2rs_enc"] = {
                "key": key, "iv": iv, "header": data[:8],
                "ciphertext": body, "trailer": data[-_TRAILER_LEN:],
            }
            return song
        return _strip_io(_Song.parse(data))

    @staticmethod
    def build(song) -> bytes:
        enc = song.pop("_a2rs_enc", None)
        plain = _Song.build(song)
        if enc is None:
            return plain
        payload = _Int32ul.build(len(plain)) + _zlib.compress(plain, _zlib.Z_BEST_COMPRESSION)
        e = _Cipher(_algorithms.AES(enc["key"]), _CTR(enc["iv"])).encryptor()
        rebuilt = enc["header"] + enc["iv"] + e.update(payload) + e.finalize()
        # keep the original ciphertext byte-for-byte (zlib-level independent)
        return rebuilt[:24] + enc["ciphertext"] + enc["trailer"]
