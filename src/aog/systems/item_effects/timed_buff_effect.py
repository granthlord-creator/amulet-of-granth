"""
Classes or Structs:
    TimedBuffEffect: Potions that grant a timed buff such as Haste, Might, Stoneskin or Sloth.

Purpose:
    This module covers every potion that adds a temporary modifier.
    Haste speeds you up, Might adds damage, Stoneskin adds defence and Sloth slows you down.
    One parameterised class avoids four nearly identical files.

Description:
    TimedBuffEffect implements BaseItemEffect and is constructed with the buff key it grants.
    It sets the buff's remaining turns from the BUFFS table on the player's StatusComponent.
    The StatsSystem applies the modifier while the buff lasts.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.constants import BUFFS
from aog.systems.item_effects.base_item_effect import BaseItemEffect


class TimedBuffEffect(BaseItemEffect):
    def __init__(self, buff: str) -> None:
        self._buff = buff

    def apply(
        self, world: World, player: Entity, target: tuple[int, ...], events: list[BaseEvent]
    ) -> None:
        spec = BUFFS[self._buff]
        player.status.buffs[self._buff] = spec.turns
        events.append(StatusAppliedEvent(player.eid, self._buff, spec.turns))
        world.log(f"{spec.display_name} for {spec.turns} turns.")
