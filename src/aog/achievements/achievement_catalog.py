"""
Classes or Structs:
    AchievementCatalog: Every achievement of the game by its key.

Purpose:
    This module loads the achievements from achievements json.
    The tracker needs their rules, and the services need their names.
    Adding an achievement of a known rule type needs no code.

Description:
    AchievementCatalog is an immutable Flyweight that is read once and shared.
    AchievementRuleFactory turns each rule record into a Strategy object.
    The file is tiny, so it is read on the main thread at start-up.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from functools import cache
from pathlib import Path

from aog.achievements.achievement_template import AchievementTemplate, AchievementTiming
from aog.achievements.rules import AchievementRuleFactory

CATALOG_PATH = Path(__file__).resolve().parent.parent / "data" / "achievements.json"


class AchievementCatalog:
    def __init__(self, templates: tuple[AchievementTemplate, ...]) -> None:
        self._templates = {template.key: template for template in templates}

    def __iter__(self) -> Iterator[AchievementTemplate]:
        return iter(self._templates.values())

    def __getitem__(self, key: str) -> AchievementTemplate:
        return self._templates[key]

    @classmethod
    @cache
    def shared(cls) -> AchievementCatalog:
        records = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        return cls(
            tuple(
                AchievementTemplate(
                    record["key"],
                    record["name"],
                    record["desc"],
                    AchievementTiming(record["timing"]),
                    AchievementRuleFactory.create(record["rule"]),
                )
                for record in records
            )
        )
