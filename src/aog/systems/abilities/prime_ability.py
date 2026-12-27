"""
Classes or Structs:
    PrimeAbility: Marks a whole group with the hero's next element.

Purpose:
    This module sets up a big reaction from a distance.
    Everyone in the area gets the same mark, whatever mark was there before.
    The hero then has the other element ready to set them off.

Description:
    Prime deals no damage and never causes a reaction by itself.
    It can only be used when at least one enemy stands in the area.
    The hero switches to the next element right away.
"""

from __future__ import annotations

from dataclasses import replace

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_ground_ability import BaseGroundAbility
from aog.systems.elements.constants import ELEMENT_COLORS, PRIME_RANGE
from aog.systems.elements.element_choice import ElementChoice
from aog.systems.elements.element_marks import ElementMarks
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview


class PrimeAbility(BaseGroundAbility):
    key = "prime"
    display_name = "Prime"
    summary = "Mark a whole group."
    cooldown = 10
    description = "Marks every enemy in the area. Deals no damage."
    glyph = "PR"
    icon_color = (200, 160, 220)
    max_range = PRIME_RANGE

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (
            Fact("Next element", self.element(player)),
            Fact("Area", FactText.square(1)),
        )

    def element(self, player: Entity) -> str:
        return ElementChoice.next(player)

    def _marked(self, world: World, player: Entity, tile: Point) -> list[Entity]:
        area = self.patch(world, player, tile)
        return [m for m in world.monsters() if m.position.point in area and world.spotted(m)]

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if any(world.spotted(m) for m in world.monsters()) else "No enemy in sight"

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        preview = super().preview(world, player, tile)
        if not preview.valid:
            return preview
        count = len(self._marked(world, player, tile))
        if not count:
            return TargetPreview((), preview.area, reason="No enemy there")
        element = self.element(player)
        note = f"{element} marks on {count}"
        return replace(preview, color=ELEMENT_COLORS[element], note=note)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        element, marked = self.element(player), self._marked(world, player, tile)
        for monster in marked:
            ElementMarks.put(monster, element)
            monster.awareness.notice(player.position.point)
        ElementChoice.switch(player)
        count = f"{len(marked)} enem{'y' if len(marked) == 1 else 'ies'}"
        world.log(f"You mark {count} with {element}.")
        return self._stats.move_time(player)
