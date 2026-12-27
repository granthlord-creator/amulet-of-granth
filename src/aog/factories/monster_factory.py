"""
Classes or Structs:
    MonsterFactory: Builds monster entities from templates.

Purpose:
    This module turns a monster key into a ready-to-fight entity.
    A kind has the same numbers on every floor, so growing heroes leave it behind.
    Every spawn path, from floor generation to tests, uses the same numbers.

Description:
    MonsterFactory is a Factory that reads the MonsterTemplate Flyweight from the ContentRegistry.
    Health is raised by HEALTH_PCT, and blows are softened to ATTACK_PCT to fit the armour rules.
    The entity gets a MonsterComponent holding the key, so it keeps sharing the template.
"""

from __future__ import annotations

from aog.components.combat_stats_component import CombatStatsComponent
from aog.components.court_component import CourtComponent
from aog.components.health_component import HealthComponent
from aog.components.monster_component import MonsterComponent
from aog.components.position_component import PositionComponent
from aog.content.constants import QUEEN
from aog.content.content_registry import ContentRegistry
from aog.content.monster_template import MonsterTemplate
from aog.core.types import Point
from aog.ecs.entity import Entity

HEALTH_PCT = 120
ATTACK_PCT = 80


class MonsterFactory:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def create(self, key: str, position: Point, eid: int) -> Entity:
        template = self._content.monsters[key]
        if template.boss:
            return self._boss(template, position, eid)
        hp = round(template.hp * HEALTH_PCT / 100)
        return Entity(
            eid=eid,
            name=template.name,
            position=PositionComponent(*position),
            health=HealthComponent(hp, hp),
            combat=CombatStatsComponent(
                round(template.attack * ATTACK_PCT / 100), template.defense
            ),
            monster=MonsterComponent(key, poison_resist=template.poison_resist),
        )

    @staticmethod
    def _boss(template: MonsterTemplate, position: Point, eid: int) -> Entity:
        """A boss is balanced by hand, so its numbers are used exactly as written."""
        return Entity(
            eid=eid,
            name=template.name,
            position=PositionComponent(*position),
            health=HealthComponent(template.hp, template.hp),
            combat=CombatStatsComponent(template.attack, template.defense),
            monster=MonsterComponent(
                template.key,
                boss=True,
                poison_resist=template.poison_resist,
                court=CourtComponent() if QUEEN in template.behaviours else None,
            ),
        )
