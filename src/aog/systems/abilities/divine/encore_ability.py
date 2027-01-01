"""
Classes or Structs:
    EncoreAbility: Hroth's second gift, which brings a beaten enemy back.

Purpose:
    This module lets the hero beat the same enemy twice.
    The second win makes every class ability ready again.
    It is a gamble, because the enemy fights back once more.

Description:
    EncoreAbility aims at the spot where somebody fell a moment ago.
    EncoreRules stands the enemy up and pays for the second win.
    Bosses never take a bow.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_targeted_ability import BaseTargetedAbility
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.faith import constants as c
from aog.systems.faith.encore_rules import EncoreRules
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview


class EncoreAbility(BaseTargetedAbility):
    key = c.ENCORE
    display_name = "Encore"
    summary = "A fallen enemy fights again."
    cooldown = 30
    description = (
        "An enemy that just died gets up with half its health. Beat it again and your "
        "class abilities are ready. It gives no experience, loot or Favour."
    )
    glyph = "EN"
    icon_color = (255, 150, 70)
    max_range = c.ENCORE_RANGE

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (Fact("Fallen within", FactText.turns(c.ENCORE_TURNS)),)

    def _bodies(self, world: World, player: Entity) -> list[Entity]:
        return [
            b
            for b in EncoreRules.waiting(world)
            if world.is_visible(*b.position.point)
            and b.position.distance_to(player.position) <= self.max_range
        ]

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if self._bodies(world, player) else "Nobody has fallen just now"

    def auto_tile(self, world: World, player: Entity) -> Point | None:
        bodies = self._bodies(world, player)
        return bodies[0].position.point if bodies else None

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        if not any(b.position.point == tile for b in self._bodies(world, player)):
            return TargetPreview(reason="Choose someone who just fell")
        return TargetPreview(area=(tile,), valid=True, color=self.icon_color)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        body = next(b for b in self._bodies(world, player) if b.position.point == tile)
        EncoreRules.call(world, body, events)
        world.log(f"AGAIN! The {body.name} gets up for an encore.", heard=True)
        return self._stats.move_time(player)
