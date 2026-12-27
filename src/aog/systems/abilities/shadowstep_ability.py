"""
Classes or Structs:
    ShadowstepAbility: Moves the hero right behind an enemy in sight.

Purpose:
    This module lets the Rogue reach an archer or slip through a closing ring of enemies.
    It only moves the hero and hides nothing, so an alert enemy stays alert.
    An enemy that hasn't noticed the Rogue can still be stabbed in the back afterwards.

Description:
    ShadowstepAbility lands on the far side of the target, or beside it when that is taken.
    The step costs as much time as a normal one and works even while rooted.
    An EntityTeleportedEvent tells the screen and the speakers about it.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_teleported_event import EntityTeleportedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_targeted_ability import BaseTargetedAbility
from aog.systems.crafts.constants import SHADOWSTEP_RANGE
from aog.systems.fov_system import FovSystem
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview


class ShadowstepAbility(BaseTargetedAbility):
    key = "shadowstep"
    display_name = "Shadowstep"
    summary = "Appear behind an enemy."
    cooldown = 10
    description = "Shadowstep: appear behind an enemy up to 5 tiles away. This doesn't hide you"
    glyph = "SS"
    icon_color = (150, 100, 210)
    max_range = SHADOWSTEP_RANGE

    def __init__(self, stats: StatsSystem, fov: FovSystem) -> None:
        self._stats = stats
        self._fov = fov

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        target = world.blocker_at(*tile) if world.game_map.in_bounds(*tile) else None
        if target is None or target.is_player or not world.spotted(target):
            return TargetPreview(reason="Choose an enemy")
        if target.position.distance_to(player.position) > self.max_range:
            return TargetPreview(reason="Too far away")
        landing = AbilityTargeting.landing_beside(world, player, target, behind=True)
        if landing is None:
            return TargetPreview(reason="No room behind it")
        return TargetPreview(area=(landing,), valid=True, color=self.icon_color)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        target, start = world.blocker_at(*tile), player.position.point
        assert target is not None
        landing = AbilityTargeting.landing_beside(world, player, target, behind=True)
        assert landing is not None
        player.position.move_to(*landing)
        self._fov.update(world)
        events.append(EntityTeleportedEvent(player.eid, *start))
        world.log(f"You step out of the shadows behind the {target.name}.")
        return self._stats.move_time(player)
