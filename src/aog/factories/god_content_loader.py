"""
Classes or Structs:
    GodContentLoader: Builds the god templates from their JSON records.

Purpose:
    This module turns gods json into typed templates.
    It checks that every god has a complete set of tastes before a run can start.
    The first floor that can hold an altar is read from the same file.

Description:
    GodContentLoader is a Factory used by the ContentLoader.
    Records are unpacked field by field, so a missing one fails while loading.
    It keeps no state and is safe to run on the loading thread.
"""

from __future__ import annotations

from typing import Any

from aog.content.god_template import Deed, GodPower, GodTemplate


class GodContentLoader:
    @classmethod
    def gods(cls, data: dict[str, Any]) -> dict[str, GodTemplate]:
        return {record["key"]: cls._god(record) for record in data["gods"]}

    @staticmethod
    def _god(record: dict[str, Any]) -> GodTemplate:
        passive = record["passive"]
        return GodTemplate(
            key=record["key"],
            name=record["name"],
            title=record["title"],
            about=record["about"],
            greeting=record["greeting"],
            color=tuple(record["color"]),
            likes=tuple(Deed(**like) for like in record["likes"]),
            love=Deed(**record["love"]),
            dislike=Deed(**record["dislike"]),
            hate=Deed(**record["hate"]),
            passive_name=passive["name"],
            passive_text=passive["text"],
            mods=dict(passive["mods"]),
            powers=tuple(GodPower(**power) for power in record["powers"]),
            wrath_line=record["wrath_line"],
            silent=record.get("silent", False),
        )
