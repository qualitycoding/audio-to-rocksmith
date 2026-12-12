"""a2rs.package.hsan — HSAN header attributes (S-022, D-010).

Python port of the header half of Rocksmith2014.NET ``AttributesCreation``
(``createAttributesHeader``): the per-song header attributes keyed by each
arrangement's persistent id, plus ``InsertRoot: Static.Songs.Headers``.
"""

from __future__ import annotations

from a2rs.package.manifest import (
    _arrangement_name,
    _cents,
    _difficulties,
    _get_dna_time,
    _load,
    _note_counts,
)
from a2rs.types import Project


def create(project: Project) -> dict:
    """Create the HSAN header dict for ``project``."""
    meta = project.meta
    dlc_lower = meta.dlc_key.lower()
    entries = {}
    for arr in project.arrangements:
        _, song, prop, _, hero, _ = _load(project, arr)
        name = _arrangement_name(arr)
        counts = _note_counts(song, hero)
        diffs = _difficulties(prop, counts, float(song.metadata.songLength))
        note_counts_hard = max(1.0, float(counts["hard"]))
        attr = {
            "AlbumArt": f"urn:image:dds:album_{dlc_lower}",
            "AlbumName": meta.album,
            "AlbumNameSort": meta.album_sort or meta.album,
            "ArrangementName": "Bass" if arr.route_mask == 4 else "Lead",
            "ArtistName": meta.artist,
            "ArtistNameSort": meta.artist_sort or meta.artist,
            "CentOffset": _cents(arr.tuning_pitch),
            "DLC": True,
            "DLCKey": meta.dlc_key,
            "DNA_Chords": _get_dna_time(song, 3),
            "DNA_Riffs": _get_dna_time(song, 2),
            "DNA_Solo": _get_dna_time(song, 1),
            "EasyMastery": round(counts["easy"] / note_counts_hard, 9),
            "LeaderboardChallengeRating": 0,
            "ManifestUrn": f"urn:database:json-db:{dlc_lower}_{name}",
            "MasterID_RDV": arr.master_id,
            "MediumMastery": round(counts["medium"] / note_counts_hard, 9),
            "NotesEasy": counts["easy"],
            "NotesHard": counts["hard"],
            "NotesMedium": counts["medium"],
            "PersistentID": arr.persistent_id.replace("-", "").upper(),
            "Representative": 1 if arr.priority == 0 else 0,
            "RouteMask": arr.route_mask,
            "Shipping": True,
            "SKU": "RS2",
            "SongDiffEasy": diffs["easy"],
            "SongDiffHard": diffs["hard"],
            "SongDifficulty": diffs["hard"],
            "SongDiffMed": diffs["medium"],
            "SongKey": meta.dlc_key,
            "SongLength": float(song.metadata.songLength),
            "SongName": meta.title,
            "SongNameSort": meta.title_sort or meta.title,
            "SongYear": meta.year,
            "Tuning": {f"string{i}": int(v) for i, v in enumerate(song.metadata.tuning)},
        }
        if song.metadata.capo > 0:
            attr["CapoFret"] = float(song.metadata.capo)
        if arr.bass_picked:
            attr["BassPick"] = 1
        entries[attr["PersistentID"]] = {"Attributes": attr}

    return {"Entries": entries, "InsertRoot": "Static.Songs.Headers"}
