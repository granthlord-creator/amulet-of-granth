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
    Helpful buffs last longer for characters with potion power, such as the Alchemist.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.constants import BUFFS
from aog.systems.crafts.potion_memory import PotionMemory
from aog.systems.crafts.shrug_off import ShrugOff
from aog.systems.item_effects.base_item_effect import BaseItemEffect
from aog.systems.traits.modifier_system import ModifierSystem

HARMFUL_BUFFS = frozenset({"sloth"})


class TimedBuffEffect(BaseItemEffect):
    def __init__(self, buff: str, modifiers: ModifierSystem) -> None:
        self._buff = buff
        self._modifiers = modifiers

    def apply(
        self, world: World, player: Entity, target: tuple[int, ...], events: list[BaseEvent]
    ) -> None:
        spec = BUFFS[self._buff]
        if ShrugOff.ignores(player, self._buff):
            world.log("You shrug it off.")
            return
        turns = spec.turns
        if self._buff not in HARMFUL_BUFFS:
            mods = self._modifiers.of(player)
            turns = int(turns * mods.pct(mk.POTION_POWER))
            turns = PotionMemory.stretch(world, player, mods, self._buff, turns)
        player.status.buffs[self._buff] = turns
        events.append(StatusAppliedEvent(player.eid, self._buff, turns))
        world.log(f"{spec.display_name} for {turns} turns.")
