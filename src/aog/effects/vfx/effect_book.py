"""
Classes or Structs:
    EffectBook: Loads and shares the data of every drawn effect.

Purpose:
    This module knows the layout of effects.json, so nothing else has to.
    The file is read once and then shared by every run and every renderer.
    A missing key simply means that an effect has no drawing yet.

Description:
    EffectBook is a Flyweight whose shared method caches the parsed file.
    It turns each record into an EffectSheet with tracks and links.
    Only text is read here, and the pictures are loaded later by the rendering side.
"""

from __future__ import annotations

import json
from functools import cache
from pathlib import Path
from typing import Any

from aog.effects.vfx.constants import ART_FPS
from aog.effects.vfx.effect_link import EffectLink
from aog.effects.vfx.effect_sheet import EffectSheet
from aog.effects.vfx.effect_track import EffectTrack

ART_DIR = Path(__file__).resolve().parents[2] / "data" / "art"
EFFECTS_DIR = ART_DIR / "effects"
RULES = ("hit", "stagger", "rate", "pace", "reach_delay", "turns", "others_only")


class EffectBook:
    def __init__(self, sheets: dict[str, EffectSheet]) -> None:
        self._sheets = sheets

    @classmethod
    @cache
    def shared(cls) -> EffectBook:
        raw = json.loads((EFFECTS_DIR / "effects.json").read_text(encoding="utf-8"))
        sources = {key: record.get("same_as", key) for key, record in raw.items()}
        return cls({key: cls._sheet(source, raw[source]) for key, source in sources.items()})

    def get(self, key: str) -> EffectSheet | None:
        return self._sheets.get(key)

    @property
    def keys(self) -> tuple[str, ...]:
        return tuple(self._sheets)

    @classmethod
    def _sheet(cls, key: str, record: dict[str, Any]) -> EffectSheet:
        rules = {name: record[name] for name in RULES if name in record}
        tracks = tuple(cls._track(key, item) for item in record["tracks"])
        return EffectSheet(key, tracks, tuple(map(cls._link, record["links"])), **rules)

    @staticmethod
    def _track(key: str, item: dict[str, Any]) -> EffectTrack:
        size, offset = tuple(item["size"]), tuple(item["offset"])
        return EffectTrack(key=key, **{**item, "size": size, "offset": offset})

    @staticmethod
    def _link(item: dict[str, Any]) -> EffectLink:
        head, tail = tuple(item.get("head", ())), tuple(item.get("tail", ()))
        return EffectLink(
            kind=item["kind"],
            source=item["from"],
            goal=item["to"],
            who=item["who"],
            start=item["start"],
            life=item.get("life", len(head) / ART_FPS),
            width=item["width"],
            bend=item["bend"],
            seed=item["seed"],
            palette=tuple(tuple(color) for color in item["palette"]),
            head=head,
            tail=tail,
        )
