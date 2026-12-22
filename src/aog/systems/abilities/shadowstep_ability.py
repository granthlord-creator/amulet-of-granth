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
    It costs no time, so the player always strikes before the enemy can turn around.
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

SHADOWSTEP_RANGE = 6


class ShadowstepAbility(BaseAbility):
    key = "shadowstep"
    display_name = "Shadowstep"
    cooldown = 8
    description = "Shadowstep: free step behind an enemy, next hit is a backstab"
    glyph = "SS"
    icon_color = (130, 110, 200)

    def __init__(self, fov: FovSystem) -> None:
        self._fov = fov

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
        return 0
