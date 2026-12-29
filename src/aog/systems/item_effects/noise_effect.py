"""
Classes or Structs:
    NoiseEffect: Scroll of Noise, waking every monster on the floor.

Purpose:
    This module implements the most dangerous scroll to read blind.
    Every monster on the floor learns where you are and comes looking.
    It is a trap scroll that teaches caution with unknown items.

Description:
    NoiseEffect implements BaseItemEffect and marks all living monsters as aware of the player.
    Each monster's last seen position becomes the player's tile.
    A NoiseShriekedEvent drives the rings and screen shake.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.noise_shrieked_event import NoiseShriekedEvent
from aog.systems.faith.silence_rules import SilenceRules
from aog.systems.item_effects.base_item_effect import BaseItemEffect


class NoiseEffect(BaseItemEffect):
    def apply(
        self, world: World, player: Entity, target: tuple[int, ...], events: list[BaseEvent]
    ) -> None:
        if SilenceRules.muted(world, player.position.point):
            world.log("The scroll shrieks without a sound.")
            return
        for monster in world.monsters():
            monster.awareness.notice(player.position.point)
        events.append(NoiseShriekedEvent(player.eid))
        world.log("A deafening shriek echoes through the halls. Everything heard that.")
