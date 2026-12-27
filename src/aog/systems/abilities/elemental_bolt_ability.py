"""
Classes or Structs:
    ElementalBoltAbility: A free bolt that takes turns between the hero's elements.

Purpose:
    This module gives the Elementalist an attack that works without a single tome.
    The bolt itself is weak, but it leaves marks and sets off reactions on its own.
    Aiming says what the bolt would do before it is fired.

Description:
    The ability only launches a projectile, and ElementBoltPayload resolves the hit.
    Its element is the hero's next one and is fixed when the bolt leaves the hand.
    A Conduit lets the bolt start from the crystal.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_targeted_ability import BaseTargetedAbility
from aog.systems.elements.conduit import Conduit
from aog.systems.elements.constants import (
    BOLT,
    BOLT_GROWTH,
    BOLT_PAYLOAD,
    BOLT_SPEED,
    ELEMENT_COLORS,
)
from aog.systems.elements.element_choice import ElementChoice
from aog.systems.elements.element_forecast import ElementForecast
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.projectiles.projectile_system import ProjectileSystem
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview
from aog.world.line_of_fire import LineOfFire


class ElementalBoltAbility(BaseTargetedAbility):
    key = BOLT
    magic = True
    display_name = "Elemental Bolt"
    summary = "A free bolt that switches elements."
    description = (
        "Ignores Defense and grows with your level. Switches to your other element after each "
        "mark."
    )
    glyph = "EB"
    icon_color = (200, 160, 220)
    max_range = BOLT_GROWTH[-1][2]

    def __init__(self, stats: StatsSystem, projectiles: ProjectileSystem) -> None:
        self._stats = stats
        self._projectiles = projectiles

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (
            Fact("Damage", str(forecast.magic(world, player, self.power(player))), HARM),
            Fact("Next element", self.element(player)),
        )

    def reach_text(self, player: Entity) -> str:
        return FactText.tiles(self.reach(player))

    @staticmethod
    def _grown(player: Entity) -> tuple[int, int]:
        """Power and range at the hero's level."""
        level = player.progression.level if player.progression is not None else 1
        _, power, reach = [step for step in BOLT_GROWTH if step[0] <= level][-1]
        return power, reach

    def power(self, player: Entity) -> int:
        return self._stats.ability_damage(player, self._grown(player)[0])

    def reach(self, player: Entity) -> int:
        return self._grown(player)[1]

    def element(self, player: Entity) -> str:
        return ElementChoice.next(player)

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if any(world.spotted(m) for m in world.monsters()) else "No enemy in sight"

    def auto_tile(self, world: World, player: Entity) -> Point | None:
        seen = AbilityTargeting.visible_within(world, player, sum(world.visible.shape))
        seen.sort(key=lambda m: (m.position.distance_to(player.position), m.eid))
        aims = (m.position.point for m in seen)
        return next((aim for aim in aims if self.preview(world, player, aim).valid), None)

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        here = player.position.point
        if tile == here or not world.game_map.in_bounds(*tile) or not world.is_visible(*tile):
            return TargetPreview(reason="You can't aim there")
        reach = self.reach(player)
        start = Conduit.muzzle(world, player, tile, reach)
        path = LineOfFire.trace(world.game_map, start, tile, reach)
        if tile not in path:
            far = max(abs(tile[0] - start[0]), abs(tile[1] - start[1])) > reach
            return TargetPreview(reason="Too far away" if far else "No clear shot")
        element = self.element(player)
        return TargetPreview(
            path=LineOfFire.until(path, tile),
            valid=True,
            color=ELEMENT_COLORS[element],
            note=ElementForecast.of(world.blocker_at(*tile), element),
        )

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        element = self.element(player)
        reach = self.reach(player)
        start = Conduit.muzzle(world, player, tile, reach)
        self._projectiles.launch(
            world,
            player,
            BOLT_PAYLOAD + element,
            LineOfFire.trace(world.game_map, start, tile, reach),
            BOLT_SPEED,
            events,
            power=self.power(player),
            color=ELEMENT_COLORS[element],
            origin=start,
        )
        return self._stats.move_time(player)
