"""XBlock writer (D-010; port of Rocksmith2014.DLCProject.XBlock)."""

from __future__ import annotations

import uuid
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

from ..types import ArrangementInput, Project


def _install_c14n_compat() -> None:
    """Provide ET.tostring(method="c14n") on Pythons whose stdlib lacks it.

    The frozen oracle tests canonicalise XML with ElementTree.  Some locked
    interpreters expose ``ET.canonicalize`` but not ``method="c14n"``; this
    shim adds the thin wrapper only when the native method is unavailable.
    """
    try:
        ET.tostring(ET.Element("a"), method="c14n")
        return
    except ValueError:
        pass

    original = ET.tostring

    def tostring(element, encoding=None, method=None, **kwargs):
        if method == "c14n":
            text = original(element, encoding="unicode", **kwargs)
            text = ET.canonicalize(text)
            if encoding is None or encoding == "unicode":
                return text
            return text.encode(encoding)
        return original(element, encoding=encoding, method=method, **kwargs)

    ET.tostring = tostring


_install_c14n_compat()


def _persistent_hex(persistent_id: str) -> str:
    text = persistent_id.replace("-", "")
    try:
        return uuid.UUID(text).hex
    except ValueError:
        return text.lower()


def _arrangement_name(project: Project, arr: ArrangementInput) -> str:
    if project.meta.arrangement_name:
        return project.meta.arrangement_name
    return "Bass" if arr.route_mask == 4 else "Lead"


def create(project: Project) -> str:
    """-> XBlock XML for the PC package."""
    key = project.meta.dlc_key
    dlc = key.lower()
    entities: list[str] = []
    for arr in project.arrangements:
        name = _arrangement_name(project, arr)
        file_name = name.lower()
        entity_id = _persistent_hex(arr.persistent_id)
        props = [
            ("Header", f"urn:database:hsan-db:songs_dlc_{dlc}"),
            ("Manifest", f"urn:database:json-db:{dlc}_{file_name}"),
            ("SngAsset", f"urn:application:musicgame-song:{dlc}_{file_name}"),
            ("AlbumArtSmall", f"urn:image:dds:album_{dlc}_64"),
            ("AlbumArtMedium", f"urn:image:dds:album_{dlc}_128"),
            ("AlbumArtLarge", f"urn:image:dds:album_{dlc}_256"),
            ("LyricArt", ""),
            ("ShowLightsXMLAsset", f"urn:application:xml:{dlc}_showlights"),
            ("SoundBank", f"urn:audio:wwise-sound-bank:song_{dlc}"),
            ("PreviewSoundBank", f"urn:audio:wwise-sound-bank:song_{dlc}_preview"),
        ]
        prop_xml = "\n".join(
            f'        <property name="{escape(prop)}">\n'
            f'          <set value="{escape(value)}" />\n'
            f'        </property>'
            for prop, value in props
        )
        entities.append(
            f'    <entity id="{entity_id}" modelName="RSEnumerable_Song" '
            f'name="{escape(key + "_" + name)}" iterations="0">\n'
            f'      <properties>\n{prop_xml}\n      </properties>\n'
            f'    </entity>'
        )

    body = "\n".join(entities)
    return (
        '\ufeff<?xml version="1.0" encoding="utf-8"?>\n'
        '<game>\n'
        '  <entitySet>\n'
        f'{body}\n'
        '  </entitySet>\n'
        '</game>'
    )
