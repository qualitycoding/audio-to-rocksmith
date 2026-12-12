"""DLC key bank/persistent/master ID persistence (D-010a)."""

from __future__ import annotations

import json
import secrets
import uuid
from dataclasses import asdict
from pathlib import Path

from ..types import BankIds, BnkIds


def _bank_ids() -> BankIds:
    return BankIds(
        soundbank_id=secrets.randbelow(2**31),
        file_id=secrets.randbelow(2**31),
        sound_id=secrets.randbelow(2**31),
        parent_bus_id=secrets.randbelow(2**31),
        action_id=secrets.randbelow(2**31),
    )


def _draw(dlc_key: str) -> dict:
    return {
        "main": asdict(_bank_ids()),
        "preview": asdict(_bank_ids()),
        "persistent_id": uuid.uuid4().hex.upper(),
        "master_id": secrets.randbelow(2**31),
        "dlc_key": dlc_key,
    }


def _to_bnk_ids(data: dict) -> BnkIds:
    return BnkIds(main=BankIds(**data["main"]), preview=BankIds(**data["preview"]))


def load_or_draw(work_dir: Path, dlc_key: str, new_ids: bool = False) -> tuple[BnkIds, str, int]:
    """ids.json reuse/draw (D-010a, D-027 item 11)."""
    work_dir.mkdir(parents=True, exist_ok=True)
    path = work_dir / "ids.json"
    if path.exists() and not new_ids:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if data.get("dlc_key") == dlc_key and "main" in data and "preview" in data:
                return _to_bnk_ids(data), str(data["persistent_id"]), int(data["master_id"])
        except (ValueError, TypeError, KeyError):
            pass

    data = _draw(dlc_key)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return _to_bnk_ids(data), str(data["persistent_id"]), int(data["master_id"])
