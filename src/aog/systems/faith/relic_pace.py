"""
Classes or Structs:
    RelicPace: Shortens waiting times for those whose god gave them the means.

Purpose:
    This module is asked whenever an ability or a spell is about to recharge.
    The First Spell stops all waiting, and a Second Thought does so once after a rewind.
    The Bookmark and the Dog-Eared Cape work on waiting times that already run.

Description:
    RelicPace is stateless and works on the waiting times in the world.
    The bookmarked power is drawn from the seed and the floor, so a replay marks the same one.
    The registries for abilities and spells use it as their last step.
"""

from __future__ import annotations

import random

from aog.content import modifier_keys as mk
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.faith.constants import DOG_EAR_TURNS, FIRST_SPELL
from aog.systems.traits.modifiers import Modifiers

SALT = 7919


class RelicPace:
    @staticmethod
    def wait(player: Entity, mods: Modifiers, turns: int) -> int:
        """The waiting time that really starts when this would be the usual one."""
        if FIRST_SPELL in player.status.buffs:
            return 0
        faith = player.faith
        if faith is not None and faith.second_thought and mods.has(mk.SECOND_THOUGHTS):
            faith.second_thought = False
            return 0
        return turns

    @staticmethod
    def mark(world: World, mods: Modifiers, keys: tuple[str, ...]) -> None:
        """Put the bookmark into one of these powers on every new floor."""
        faith = world.hero.faith
        if faith is None or not mods.has(mk.BOOKMARK) or faith.bookmark[0] == world.floor:
            return
        if keys:
            rng = random.Random(world.seed * SALT + world.floor)
            faith.bookmark = (world.floor, rng.choice(sorted(keys)))

    @staticmethod
    def hurry(world: World, mods: Modifiers) -> None:
        """Let a turn count twice for the bookmarked power."""
        faith = world.hero.faith
        if faith is None or not mods.has(mk.BOOKMARK):
            return
        key = faith.bookmark[1]
        if world.cooldowns.get(key, 0) > 0:
            world.cooldowns[key] -= 1

    @staticmethod
    def missed(world: World, mods: Modifiers) -> None:
        """An enemy's magic went wide, which shortens the longest waiting time."""
        if not mods.has(mk.DOG_EARED_CAPE):
            return
        key = max(sorted(world.cooldowns), key=lambda k: world.cooldowns[k], default="")
        if key and world.cooldowns[key] > 0:
            world.cooldowns[key] = max(0, world.cooldowns[key] - DOG_EAR_TURNS)
            world.log("It misses. You find your page again a little sooner.", heard=True)
