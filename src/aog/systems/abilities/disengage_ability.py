"""
Classes or Structs:
    DisengageAbility: Shoots the enemy next to the hero and leaps away from it.

Purpose:
    This module gets a Ranger out of melee, where a bow is at its worst.
    The shot is weak, because the leap is what the hero pays for.
    With Light Feet the hero is also faster for a few turns.

Description:
    DisengageAbility shoots first and moves second, so the arrow starts beside the enemy.
    LeapBack chooses the landing, and the preview shows it.
    The shot is flat: it is always half a shot and never too close.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.content import modifier_keys as mk
from aog.events.entity_moved_event import EntityMovedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_shot_ability import BaseShotAbility
from aog.systems.crafts.leap_back import LeapBack
from aog.systems.fov_system import FovSystem
from aog.systems.ranged.constants import (
    DISENGAGE_SHARE,
    LEAP_BACK,
    LIGHT_FEET,
    LIGHT_FEET_TURNS,
)
from aog.systems.ranged.ranged_system import RangedSystem
from aog.systems.ranged.trick_shot import TrickShot
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview
from aog.world.line_of_fire import LineOfFire


class DisengageAbility(BaseShotAbility):
    key = "disengage"
    display_name = "Disengage"
    summary = "Shoot an enemy next to you and leap back."
    cooldown = 8
    description = "Shoots an enemy next to you, then leaps back up to 3 tiles."
    glyph = "DI"
    icon_color = (150, 190, 170)
    trick = TrickShot(key, DISENGAGE_SHARE, flat=True)

    def __init__(self, ranged: RangedSystem, stats: StatsSystem, fov: FovSystem) -> None:
        super().__init__(ranged)
        self._stats = stats
        self._fov = fov

    def reach_text(self, player: Entity) -> str:
        return "1 tile"

    def unavailable(self, world: World, player: Entity) -> str | None:
        if "rooted" in player.status.buffs:
            return "You can't move"
        if not AbilityTargeting.adjacent(world, player):
            return "No enemy next to you"
        reason = super().unavailable(world, player)
        return "No room to leap back" if reason == "No enemy to shoot at" else reason

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        target = AbilityTargeting.adjacent_at(world, player, tile)
        if target is None:
            return TargetPreview(reason="Choose an enemy next to you")
        look = super().preview(world, player, tile)
        if not look.valid:
            return look
        landing = LeapBack.landing(world, player, target)
        if landing is None:
            return TargetPreview(reason="No room to leap back")
        leap = LineOfFire.trace(world.game_map, player.position.point, landing, LEAP_BACK)
        path = LineOfFire.until(leap, landing)
        return TargetPreview(path, (tile, landing), True, color=self.icon_color)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        target = AbilityTargeting.adjacent_at(world, player, tile)
        assert target is not None
        landing = LeapBack.landing(world, player, target)
        cost = super().activate(world, player, events, tile)
        if landing is not None:
            events.append(EntityMovedEvent(player.eid, *player.position.point))
            player.position.move_to(*landing)
            self._fov.update(world)
        world.log("You shoot and leap back!")
        if self._stats.modifiers.of(player).has(mk.LIGHT_FEET):
            player.status.buffs[LIGHT_FEET] = LIGHT_FEET_TURNS
            events.append(StatusAppliedEvent(player.eid, LIGHT_FEET, LIGHT_FEET_TURNS))
        return cost
