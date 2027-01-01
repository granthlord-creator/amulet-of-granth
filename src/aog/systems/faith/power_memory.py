"""
Classes or Structs:
    PowerMemory: Remembers which powers the hero used in this fight and in this run.

Purpose:
    This module counts abilities, spells, scrolls and potions for Ozmund.
    New ones please him, and the same one again and again is what he can't forgive.
    The last power is kept too, because Footnote repeats it.

Description:
    PowerMemory is stateless and writes into the hero's FaithComponent.
    Commands ask it beforehand whether a use would be one too many.
    Uses only count while an enemy is after the hero.
"""

from __future__ import annotations

from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.faith.constants import FIRST_USE, NEW_IDEA_PCT, OZMUND, REPEATS_HATED
from aog.systems.faith.foe_watch import FoeWatch

ABILITY, SPELL = "ability", "spell"


class PowerMemory:
    @staticmethod
    def too_often(world: World, key: str) -> bool:
        """Whether using this power now would be the fourth time in this fight."""
        faith = world.hero.faith
        if faith is None or faith.god != OZMUND or faith.uses.get(key, 0) < REPEATS_HATED - 1:
            return False
        return bool(FoeWatch.after(world)) and not BossRules.fighting(world)

    @staticmethod
    def note(world: World, key: str) -> bool:
        """Count a use; True when the hero had never used this before."""
        faith = world.hero.faith
        if faith is None:
            return False
        if FoeWatch.after(world):
            faith.uses[key] = faith.uses.get(key, 0) + 1
        if key in faith.tried:
            return False
        faith.tried.add(key)
        faith.tell(FIRST_USE)
        return True

    @staticmethod
    def remember(
        world: World, kind: str, key: str, tile: Point | None, source: Point | None = None
    ) -> None:
        """Keep the power for a Footnote."""
        if world.hero.faith is not None:
            world.hero.faith.last_power = (kind, key, tile, source)

    @staticmethod
    def pace(player: Entity, key: str, turns: int) -> int:
        """A New Idea makes the first use in a fight recharge sooner."""
        faith = player.faith
        if faith is None or faith.uses.get(key, 0) > 1 or not faith.foes:
            return turns
        return max(1, turns * (100 - NEW_IDEA_PCT) // 100)
