"""
Classes or Structs:
    GuardHabits: What a hero gains from a dodged or blocked blow.

Purpose:
    This module turns a good defense into an attack.
    A sword answers a dodge or a block with a hit that takes no time.
    Ringing gauntlets make the hit after a block land harder.

Description:
    GuardHabits is stateless and gives the hero waiting buffs.
    CombatSystem and ShieldTraits call it, and MoveCommand spends the free hit.
    The free hit comes once per turn, so a crowd doesn't give a whole row of them.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.habits.constants import RINGING, RIPOSTE, RIPOSTE_STAMP
from aog.systems.traits.modifiers import Modifiers


class GuardHabits:
    @staticmethod
    def avoided(world: World, player: Entity, mods: Modifiers, blocked: bool) -> None:
        status = player.status
        if blocked and mods.has(mk.RINGING):
            status.buffs[RINGING] = 1
        if mods.has(mk.RIPOSTE) and status.stamps.get(RIPOSTE_STAMP) != world.ticks:
            status.stamps[RIPOSTE_STAMP] = world.ticks
            status.buffs[RIPOSTE] = 1

    @staticmethod
    def spend_riposte(player: Entity, mods: Modifiers) -> bool:
        """Whether the next hit is free; it is lost when the sword is no longer in hand."""
        ready = player.status.buffs.pop(RIPOSTE, None) is not None
        return ready and mods.has(mk.RIPOSTE)
