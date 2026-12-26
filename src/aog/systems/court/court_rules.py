"""
Classes or Structs:
    CourtRules: Answers questions about the Queen and resets her hall.

Purpose:
    This module tells the rest of the game what the Queen's barrier covers.
    Blows, screens and the coffins all need the same answer.
    It also puts the hall back in order when the hero leaves it.

Description:
    CourtRules is a stateless domain service that reads the CourtComponent.
    The gate in her health is the lowest value that any damage can bring her to.
    A reset keeps only the number of waves that were already paid for.
"""

from __future__ import annotations

from aog.components.court_component import CourtComponent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.court.constants import COFFIN_BLOWS, CRAWL_EVERY, MARKS
from aog.world.prop_type import PropType


class CourtRules:
    @staticmethod
    def queen(world: World) -> Entity | None:
        """Whoever holds court on this floor, alive or not."""
        for entity in world.entities[1:]:
            if entity.monster is not None and entity.monster.court is not None:
                return entity
        return None

    @staticmethod
    def court(queen: Entity) -> CourtComponent:
        assert queen.monster is not None and queen.monster.court is not None
        return queen.monster.court

    @classmethod
    def shielded(cls, entity: Entity) -> bool:
        monster = entity.monster
        return monster is not None and monster.court is not None and monster.court.shielded

    @staticmethod
    def next_gate(queen: Entity, waves: int) -> int:
        """The health she can't fall below before the wave after this many."""
        if waves >= len(MARKS):
            return 0
        return queen.health.base_max_hp * MARKS[waves] // 100

    @classmethod
    def seat(cls, world: World, queen: Entity) -> None:
        """Count the coffins of the hall and put the barrier around them."""
        court = cls.court(queen)
        court.seated = True
        court.coffins = dict.fromkeys(cls.coffin_tiles(world), COFFIN_BLOWS)
        court.until_spawn = CRAWL_EVERY
        queen.health.gate = cls.next_gate(queen, 0)

    @classmethod
    def coffin_tiles(cls, world: World) -> tuple[Point, ...]:
        return cls._props(world, PropType.ROYAL_COFFIN)

    @classmethod
    def grave(cls, world: World) -> tuple[Point, ...]:
        return cls._props(world, PropType.ROYAL_GRAVE)

    @staticmethod
    def _props(world: World, kind: PropType) -> tuple[Point, ...]:
        found = (world.game_map.prop == kind).nonzero()
        return tuple((int(x), int(y)) for x, y in zip(*found))

    @classmethod
    def dismiss(cls, world: World) -> None:
        """Send the army away and close every coffin, because the hero leaves the hall."""
        queen = cls.queen(world)
        if queen is None or not queen.alive:
            return
        assert queen.monster is not None
        queen.monster.court = CourtComponent(paid=cls.court(queen).paid)
        world.entities = [world.hero, queen]
        cls.seat(world, queen)
