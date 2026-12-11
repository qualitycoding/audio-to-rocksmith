"""a2rs.cli — interface stub (D-002, D-011). Implemented in S-018."""

from __future__ import annotations


def main(argv: list[str] | None = None) -> int:
    """maps A2RSError subclasses to exit codes (D-011); honours A2RS_FAULT with A2RS_TESTING=1 (D-024 item 16)."""
    raise NotImplementedError
