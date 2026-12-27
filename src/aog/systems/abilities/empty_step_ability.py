"""
Classes or Structs:
    EmptyStepAbility: Swaps places with an enemy a few tiles away.

Purpose:
    This module lets a Monk slip out of a crowd and leave an enemy in the middle of it.
    The next blow or arrow meant for the Monk this turn hits that enemy instead.
    It also brings archers and casters within reach of a throw.

Description:
    EmptyStepAbility accepts any enemy in sight within its range, however heavy it is.
    The hero's CraftComponent remembers who took the place, and FlowingWater reads it.
    TimeSystem forgets it again once the turn is over.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.systems.abilities.base_targeted_ability import BaseTargetedAbility
from aog.systems.crafts.constants import STEP_RANGE
from aog.systems.fov_system import FovSystem
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview


class EmptyStepAbility(BaseTargetedAbility):
    key = "empty_step"
    display_name = "Empty Step"
    summary = "Swap places with an enemy."
    cooldown = 10
    description = (
        "Empty Step: swap places with an enemy up to 3 tiles away. "
        "The next blow or arrow aimed at you this turn hits it instead"
    )
    glyph = "ES"
    icon_color = (176, 150, 240)
    max_range = STEP_RANGE

    def __init__(self, stats: StatsSystem, fov: FovSystem) -> None:
        self._stats = stats
        self._fov = fov

    def unavailable(self, world: World, player: Entity) -> str | None:
        if "rooted" in player.status.buffs:
            return "You can't move"
        return super().unavailable(world, player)

    def auto_tile(self, world: World, player: Entity) -> Point | None:
        """The nearest enemy that a normal step can't reach, else the nearest one."""
        seen = [m for m in world.monsters() if world.spotted(m)]
        near = [m for m in seen if m.position.distance_to(player.position) <= self.max_range]
        far = [m for m in near if m.position.distance_to(player.position) > 1] or near
        ranked = [(m.position.distance_to(player.position), m.eid, m.position.point) for m in far]
        return min(ranked)[2] if ranked else None

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        if not world.game_map.in_bounds(*tile):
            return TargetPreview(reason="Choose an enemy")
        target = world.blocker_at(*tile)
        if target is None or target.is_player or not world.spotted(target):
            return TargetPreview(reason="Choose an enemy")
        if target.position.distance_to(player.position) > self.max_range:
            return TargetPreview(reason="Too far away")
        return TargetPreview(area=(tile,), valid=True, color=self.icon_color)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        target = world.blocker_at(*tile)
        assert target is not None
        mine = player.position.point
        events.append(EntityMovedEvent(player.eid, *mine))
        events.append(EntityMovedEvent(target.eid, *tile))
        player.position.move_to(*tile)
        target.position.move_to(*mine)
        target.awareness.notice(tile)
        self._fov.update(world)
        if player.craft is not None:
            player.craft.stand_in = target.eid
        world.log(f"You step into the {target.name}'s place, and it stands in yours.")
        return self._stats.move_time(player)
