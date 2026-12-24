"""
Classes or Structs:
    MonsterFactory: Builds monster entities from templates, scaled to floor depth.

Purpose:
    This module turns a monster key into a ready-to-fight entity.
    Deeper floors make the same monster tougher, hitting harder and armoured better.
    Every spawn path, from floor generation to tests, uses the same scaling.

Description:
    MonsterFactory is a Factory that reads the MonsterTemplate Flyweight from the ContentRegistry.
    Health is raised by HEALTH_PCT and grows per floor, attack every three and defence every four.
    The entity shares its template by key, and ambushers start out lurking in hiding.
"""

from __future__ import annotations

from aog.components.awareness_component import AwarenessComponent
from aog.components.combat_stats_component import CombatStatsComponent
from aog.components.health_component import HealthComponent
from aog.components.monster_component import MonsterComponent
from aog.components.position_component import PositionComponent
from aog.content.constants import AMBUSHER
from aog.content.content_registry import ContentRegistry
from aog.core.types import Point
from aog.ecs.entity import Entity

HEALTH_PCT = 120


class MonsterFactory:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def create(self, key: str, floor: int, position: Point, eid: int) -> Entity:
        template = self._content.monsters[key]
        depth = floor - 1
        hp = round(template.hp * (10 + depth) * HEALTH_PCT / 1000)
        return Entity(
            eid=eid,
            name=template.name,
            position=PositionComponent(*position),
            health=HealthComponent(hp, hp),
            combat=CombatStatsComponent(
                template.attack + depth // 3, template.defense + depth // 4
            ),
            awareness=AwarenessComponent(lurking=AMBUSHER in template.behaviours),
            monster=MonsterComponent(key),
        )
