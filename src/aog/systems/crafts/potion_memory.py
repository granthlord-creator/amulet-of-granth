"""
Classes or Structs:
    PotionMemory: Remembers drunk potions and makes some of them last much longer.

Purpose:
    This module keeps the potions a hero has tasted, which Fine Distilling can brew again.
    It also holds the rule of Long Brew: far longer effects, but only one of them at a time.
    Haste gets less extra time than the others, because it is the strongest.

Description:
    PotionMemory is stateless and keeps its notes in the hero's CraftComponent.
    ItemUseSystem reports every potion that was drunk.
    TimedBuffEffect asks it for the length of a helpful effect.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.constants import BUFFS
from aog.systems.crafts.constants import LONG_BREW_FACTOR, LONG_HASTE_FACTOR
from aog.systems.traits.modifiers import Modifiers


class PotionMemory:
    @staticmethod
    def taste(player: Entity, key: str) -> None:
        if player.craft is not None and key not in player.craft.tasted:
            player.craft.tasted.append(key)

    @staticmethod
    def stretch(world: World, player: Entity, mods: Modifiers, buff: str, turns: int) -> int:
        """The turns that a helpful potion lasts; a long one ends the one before it."""
        craft = player.craft
        if craft is None or not mods.has(mk.LONG_BREW):
            return turns
        old, craft.long_brew = craft.long_brew, buff
        if old != buff and player.status.buffs.pop(old, 0):
            world.log(f"You are no longer {BUFFS[old].display_name.lower()}.")
        return turns * (LONG_HASTE_FACTOR if buff == "haste" else LONG_BREW_FACTOR)
