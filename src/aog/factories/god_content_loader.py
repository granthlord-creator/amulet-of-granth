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

from collections.abc import Mapping
from typing import Any

from aog.content.god_template import Deed, GodPower, GodTemplate, LastGift
from aog.content.item_template import ItemTemplate


class GodContentLoader:
    @classmethod
    def gods(
        cls, data: dict[str, Any], items: Mapping[str, ItemTemplate]
    ) -> dict[str, GodTemplate]:
        relics = [item for item in items.values() if item.relic]
        return {
            record["key"]: cls._god(
                record, tuple(item.key for item in relics if item.relic == record["key"])
            )
            for record in data["gods"]
        }

    @staticmethod
    def _god(record: dict[str, Any], relics: tuple[str, ...]) -> GodTemplate:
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
            relic_line=record["relic_line"],
            relics=relics,
            hall=tuple(record["hall"]),
            last=LastGift(**record["last"]) if "last" in record else None,
            silent=record.get("silent", False),
        )
