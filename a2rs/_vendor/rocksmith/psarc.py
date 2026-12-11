"""Vendored pyrocksmith PSARC stub (D-003, D-025 item 9). Implemented in S-020."""

from __future__ import annotations


class PSARC:
    def __init__(self, *args, **kwargs):
        raise NotImplementedError


def __getattr__(name: str):
    raise NotImplementedError(f"a2rs._vendor.rocksmith.psarc.{name} is not vendored yet (S-020)")
