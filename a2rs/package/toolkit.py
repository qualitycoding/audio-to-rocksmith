"""a2rs.package.toolkit — toolkit.version content (D-010, D-026 item 14)."""

from __future__ import annotations

from ..types import Project


def create(project: Project) -> str:
    """-> toolkit.version content, no trailing newline (oracle-compatible)."""
    return (
        f"Toolkit version: {project.meta.builder_version}\n"
        f"Package Author: {project.meta.author}\n"
        f"Package Version: {project.meta.version}\n"
        "Package Comment: Remastered"
    )
