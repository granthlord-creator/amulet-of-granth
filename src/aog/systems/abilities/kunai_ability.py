"""
Classes or Structs:
    KunaiAbility: Throws one of the Rogue's three knives.

Purpose:
    This module gives the Rogue a way to open or finish a fight from afar.
    A throw takes half a turn, and a knife that hits an unaware enemy counts as a backstab.
    Thrown knives come back over time, so the Rogue never has to pick them up.

Description:
    KunaiAbility launches a projectile whose hit is resolved by KunaiPayload.
    The CraftComponent counts the knives, and CraftClock gives them back.
    The path is traced with LineOfFire, so walls stop a throw like an arrow.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_targeted_ability import BaseTargetedAbility
from aog.systems.crafts.ability_pace import AbilityPace
from aog.systems.crafts.constants import (
    KUNAI_COLOR,
    KUNAI_EVERY,
    KUNAI_PAYLOAD,
    KUNAI_RANGE,
    KUNAI_SHARE,
    KUNAI_SPEED,
)
from aog.systems.damage_scaling import DamageScaling
from aog.systems.projectiles.projectile_system import ProjectileSystem
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview
from aog.world.line_of_fire import LineOfFire


class KunaiAbility(BaseTargetedAbility):
    key = "kunai"
    display_name = "Kunai"
    summary = "Throw one of 3 knives that return."
    description = (
        "Kunai: throw one of three knives up to 5 tiles in half a turn. "
        "An enemy that hasn't noticed you takes triple damage"
    )
    glyph = "KU"
    icon_color = KUNAI_COLOR
    max_range = KUNAI_RANGE

    def __init__(self, stats: StatsSystem, projectiles: ProjectileSystem) -> None:
        self._stats = stats
        self._projectiles = projectiles

    def power(self, player: Entity) -> int:
        stats = self._stats.derive(player)
        return DamageScaling.technique(stats.weapon, stats.dexterity, KUNAI_SHARE)

    def charges(self, player: Entity) -> int | None:
        return player.craft.kunai if player.craft is not None else 0

    def note(self, player: Entity) -> str:
        text = f"Hits for {self.power(player)}."
        wait = player.craft.kunai_wait if player.craft is not None else 0
        return f"{text} The next one returns in {wait} turns." if wait else text

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if self.charges(player) else "No Kunai left"

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        start = player.position.point
        if tile == start or not world.game_map.in_bounds(*tile) or not world.is_visible(*tile):
            return TargetPreview(reason="You can't throw there")
        path = LineOfFire.trace(world.game_map, start, tile, self.max_range)
        if tile not in path:
            far = max(abs(tile[0] - start[0]), abs(tile[1] - start[1])) > self.max_range
            return TargetPreview(reason="Too far to throw" if far else "No clear throw")
        return TargetPreview(path=LineOfFire.until(path, tile), valid=True)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None and player.craft is not None
        craft = player.craft
        if not craft.kunai_wait:
            mods = self._stats.modifiers.of(player)
            craft.kunai_wait = AbilityPace.turns(mods, KUNAI_EVERY)
        craft.kunai -= 1
        path = LineOfFire.trace(world.game_map, player.position.point, tile, self.max_range)
        self._projectiles.launch(
            world,
            player,
            KUNAI_PAYLOAD,
            path,
            KUNAI_SPEED,
            events,
            power=self.power(player),
            color=KUNAI_COLOR,
            style="arrow",
        )
        return self._stats.move_time(player) // 2
