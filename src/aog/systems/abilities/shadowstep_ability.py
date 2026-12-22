"""
Classes or Structs:
    ShadowstepAbility: Rogue ability that appears behind the nearest visible enemy.

Purpose:
    This module gives the rogue a way to open a fight on their own terms.
    Stepping behind an enemy readies an ambush, so the next blow counts as a backstab.
    It also works as a quick escape across a room.

Description:
    ShadowstepAbility implements the BaseAbility Strategy using AbilityTargeting for the tile.
    It moves the player, recomputes the field of view and grants the ambush buff.
    An EntityTeleportedEvent with the old position drives the same effect as Blink.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_teleported_event import EntityTeleportedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.constants import BUFFS
from aog.systems.fov_system import FovSystem
from aog.systems.stats_system import StatsSystem

SHADOWSTEP_RANGE = 6


class ShadowstepAbility(BaseAbility):
    key = "shadowstep"
    display_name = "Shadowstep"
    cooldown = 8
    description = "Shadowstep: appear behind the nearest enemy, next hit is a backstab"
    glyph = "SS"
    icon_color = (130, 110, 200)

    def __init__(self, fov: FovSystem, stats: StatsSystem) -> None:
        self._fov = fov
        self._stats = stats

    def _landing(self, world: World, player: Entity) -> tuple[int, int] | None:
        target = AbilityTargeting.nearest_visible(world, player, SHADOWSTEP_RANGE)
        if target is None:
            return None
        return AbilityTargeting.landing_beside(world, player, target, behind=True)

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if self._landing(world, player) else "No enemy to step behind"

    def activate(self, world: World, player: Entity, events: list[BaseEvent]) -> int:
        landing = self._landing(world, player)
        assert landing is not None
        position = player.position
        events.append(EntityTeleportedEvent(player.eid, position.x, position.y))
        position.move_to(*landing)
        self._fov.update(world)
        player.status.buffs["ambush"] = BUFFS["ambush"].turns
        events.append(StatusAppliedEvent(player.eid, "ambush", BUFFS["ambush"].turns))
        world.log("You step through the shadows.")
        return self._stats.move_time(player)
