"""
Classes or Structs:
    ChampionRules: Small questions about what a monster's traits change.

Purpose:
    This module tells the other rules how traits bend their numbers.
    Speed, sight, dodging and crowd control each need only one line where they are used.
    Ordinary monsters pass through every method unchanged.

Description:
    ChampionRules is a stateless helper that reads the ChampionComponent.
    All methods are pure functions, so previews and tooltips may call them too.
    Trait keys match the champions data file.
"""

from __future__ import annotations

from aog.ecs.entity import Entity
from aog.systems.champions.constants import FRENZY_PCT, SWIFT_PCT, WATCHFUL_PCT


class ChampionRules:
    @staticmethod
    def has(entity: Entity, trait: str) -> bool:
        monster = entity.monster
        return monster is not None and monster.champion is not None and monster.champion.has(trait)

    @classmethod
    def speed(cls, entity: Entity, speed: int) -> int:
        if cls.has(entity, "swift"):
            speed = speed * (100 + SWIFT_PCT) // 100
        if cls.has(entity, "frenzied"):
            speed = speed * (100 + FRENZY_PCT * entity.monster.champion.pace) // 100
        return speed

    @classmethod
    def perception(cls, entity: Entity, perception: int) -> int:
        if cls.has(entity, "watchful"):
            return min(100, perception * WATCHFUL_PCT // 100)
        return perception

    @classmethod
    def dodge(cls, attacker: Entity, dodge: float) -> float:
        """The hero's chance to dodge this attacker."""
        return dodge / 2 if cls.has(attacker, "precise") else dodge

    @classmethod
    def control(cls, entity: Entity, amount: int) -> int:
        """Turns or energy lost to a stun, freeze, slow or fright."""
        steady = cls.has(entity, "unshaken") or (entity.monster is not None and entity.monster.boss)
        return (amount + 1) // 2 if steady else amount

    @staticmethod
    def spell_might(caster: Entity) -> int:
        """Extra damage of a brutal caster's spells and arrows."""
        monster = caster.monster
        return monster.champion.might if monster is not None and monster.champion else 0
