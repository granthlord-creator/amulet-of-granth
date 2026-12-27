"""
Classes or Structs:
    ElementalWallAbility: Raises a short wall of the hero's next element.

Purpose:
    This module lets the Elementalist close a corridor for a few turns.
    Enemies can walk through the wall, but every step into it hurts and marks them.
    The Bolt has its other element ready at once to make them react.

Description:
    The wall stands across the line between the hero and the aimed tile, never at a slant.
    A slanted wall would have gaps, because creatures also walk diagonally.
    ElementWall hits the enemies that step into it.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_ground_ability import BaseGroundAbility
from aog.systems.elements.constants import (
    ELEMENT_COLORS,
    WALL,
    WALL_POWER,
    WALL_RANGE,
    WALL_TURNS,
)
from aog.systems.elements.element_choice import ElementChoice
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.stats_system import StatsSystem
from aog.systems.zones.zone_system import ZoneSystem


class ElementalWallAbility(BaseGroundAbility):
    key = WALL
    magic = True
    display_name = "Elemental Wall"
    summary = "A wall that hurts and marks."
    cooldown = 15
    description = "A wall 3 tiles wide. Each enemy step into it hurts and leaves a mark."
    glyph = "EW"
    icon_color = (200, 160, 220)
    max_range = WALL_RANGE

    def __init__(self, stats: StatsSystem, zones: ZoneSystem) -> None:
        self._stats = stats
        self._zones = zones

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        damage = forecast.magic(world, player, self.power(player))
        return (
            Fact("Damage", f"{damage} a step", HARM),
            Fact("Next element", self.element(player)),
            FactText.duration(WALL_TURNS),
        )

    def power(self, player: Entity) -> int:
        return self._stats.ability_damage(player, WALL_POWER)

    def element(self, player: Entity) -> str:
        return ElementChoice.next(player)

    def patch(self, world: World, player: Entity, tile: Point) -> tuple[Point, ...]:
        (x, y), (px, py) = tile, player.position.point
        across = (0, 1) if abs(x - px) >= abs(y - py) else (1, 0)
        row = ((x + across[0] * i, y + across[1] * i) for i in (-1, 0, 1))
        game_map = world.game_map
        return tuple(p for p in row if game_map.in_bounds(*p) and game_map.walkable[p])

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        element = self.element(player)
        for x, y in self.patch(world, player, tile):
            self._zones.create(
                world,
                player,
                WALL,
                ((x, y),),
                WALL_TURNS,
                events,
                power=self.power(player),
                color=ELEMENT_COLORS[element],
                data={"x": x, "y": y, "element": element, "spell": f"{WALL}_{element}"},
            )
        ElementChoice.switch(player)
        world.log(f"A wall of {element} rises from the floor.")
        return self._stats.move_time(player)
