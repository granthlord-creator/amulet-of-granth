"""
Classes or Structs:
    ThemeContentLoader: Builds theme templates from their JSON records.

Purpose:
    This module keeps the reading of themes out of the main content loader.
    Designers can add a theme to the file without touching any code.
    Lists become tuples here, so templates can be shared freely.

Description:
    ThemeContentLoader is a stateless Factory for ThemeTemplate objects.
    The result is a dictionary by theme key in the order of the file.
    It only reads plain data, so it is safe on worker threads.
"""

from __future__ import annotations

from typing import Any

from aog.content.theme_template import ThemeMember, ThemeTemplate


class ThemeContentLoader:
    @staticmethod
    def themes(records: list[dict[str, Any]]) -> dict[str, ThemeTemplate]:
        def members(record: dict[str, Any], name: str) -> tuple[ThemeMember, ...]:
            return tuple(ThemeMember(**member) for member in record[name])

        return {
            r["key"]: ThemeTemplate(
                r["key"],
                r["branch"],
                tuple(r["floors"]),
                members(r, "monsters"),
                members(r, "packs"),
                members(r, "area"),
            )
            for r in records
        }
