"""Vendored pyrocksmith crypto stub (D-003, D-025 item 9). Implemented in S-020."""

from __future__ import annotations


def decrypt_sng(*args, **kwargs):
    raise NotImplementedError


def encrypt_sng(*args, **kwargs):
    raise NotImplementedError


def __getattr__(name: str):
    raise NotImplementedError(f"a2rs._vendor.rocksmith.crypto.{name} is not vendored yet (S-020)")
