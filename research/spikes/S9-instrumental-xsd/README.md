# S9 — instrumental XML schema (S-001 action 2), 2026-09-24

`gen_xsd.py` generates `tests/schema/instrumental.xsd` from a spec built from:
1. the element/attribute vocabulary written by Rocksmith2014.XML @ b87c9a3 (`WriteXml` methods in src/Rocksmith2014.XML/*.cs);
2. a usage survey of all 10 instrumental XML fixtures in the Rocksmith2014.NET tests.
Song-level children use `xs:all` (the reference reader is order-independent; fixtures come from several tools).

`validate.py` → `result.json`: **10/10 fixtures valid; 8/8 deliberate corruptions rejected**
(missing string, fret 25, string 6, unknown element, missing ebeats, level without anchors, phrase without name, non-numeric time).

Correction during the spike: a first draft contained three attributes that are not in the reference source
(`bendValue@unk5`, `arrangementProperties@routeMask`, `song/internalName`). They were removed after a grep of the
source; results above are for the corrected schema (sha256 6f1985f7…).

Limits: the XSD permits string indexes 0–5 for bass too; per-instrument limits are the D-018 validator's job.
It checks structure and types, not semantics (e.g. anchors covering notes) — also D-018.
