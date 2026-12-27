"""
Classes or Structs:
    RampageRules: What a kill gives to a rampaging hero.

Purpose:
    This module holds the reward for killing while Rampage lasts.
    Every kill makes the next step or attack free, however many enemies fall at once.
    With Red Mist a kill also makes the Rampage itself longer, up to a limit.

Description:
    RampageRules is stateless and writes to the hero's buffs and CraftComponent.
    Blows, arrows and the bleeding of Rend all report their kills here.
    CraftClock forgets the extra turns once the Rampage is over.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.ecs.entity import Entity
from aog.systems.crafts.constants import MIST_TURNS
from aog.systems.traits.modifiers import Modifiers

RAMPAGE = "rampage"


class RampageRules:
    @staticmethod
    def feed(player: Entity, mods: Modifiers) -> None:
        buffs, craft = player.status.buffs, player.craft
        if RAMPAGE not in buffs:
            return
        buffs["free_move"] = 1
        if craft is not None and mods.has(mk.RED_MIST) and craft.mist < MIST_TURNS:
            craft.mist += 1
            buffs[RAMPAGE] += 1

    @staticmethod
    def settle(player: Entity) -> None:
        """Forget the extra turns when no Rampage is running."""
        if player.craft is not None and RAMPAGE not in player.status.buffs:
            player.craft.mist = 0
