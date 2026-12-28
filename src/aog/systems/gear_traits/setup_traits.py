"""
Classes or Structs:
    SetupTraits: Traits of small gear that pay off when something else set them up.

Purpose:
    This module rewards heroes whose pieces of gear work together.
    One item poisons, chills or blocks, and another one makes that worth more.
    The two always sit in different slots, so they can be worn at the same time.

Description:
    SetupTraits is a stateless rule Strategy used by OutgoingDamageRules and CombatSystem.
    Ringing and Kindled are waiting buffs that the next hit uses up.
    Burning, poison, bleeding and cold are read straight from the enemy.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.ecs.entity import Entity
from aog.systems.gear_traits.constants import IMPATIENT, SHOWY_LOSS_PCT
from aog.systems.habits.constants import KINDLED, RINGING
from aog.systems.traits.modifiers import Modifiers

CHILLED = ("slowed", "frozen")
WOUNDS = ("venom", "poison_dot", "blood", "blade_poison", "rend", "blood_curse")


class SetupTraits:
    @classmethod
    def factor(cls, target: Entity, mods: Modifiers) -> float:
        """Bonus for every kind of damage."""
        festering = mods.get(mk.FESTERING)
        return 1 + festering / 100 if festering and cls.is_festering(target) else 1.0

    @staticmethod
    def weapon_factor(player: Entity, target: Entity, mods: Modifiers) -> float:
        """Bonus for hits and shots with a weapon."""
        factor = 1.0
        if RINGING in player.status.buffs:
            factor *= 1 + mods.get(mk.RINGING) / 100
        if KINDLED in target.status.buffs:
            factor *= 1 + mods.get(mk.KINDLED) / 100
        if IMPATIENT in player.status.buffs and mods.has(mk.IMPATIENT):
            factor /= 2
        return factor * SetupTraits.mood_factor(mods)

    @staticmethod
    def mood_factor(mods: Modifiers) -> float:
        """What Boastful, Jealous and Patient weapons always change, whoever the target is."""
        bonus = 1 + (mods.get(mk.BOASTFUL) + mods.get(mk.JEALOUS)) / 100
        return bonus * (1 - mods.get(mk.PATIENT) / 100)

    @classmethod
    def shown(cls, damage: int, mods: Modifiers) -> int:
        """A damage number for the interface, with the mood of the weapon counted in."""
        return round(damage * cls.mood_factor(mods))

    @staticmethod
    def keen(target: Entity, mods: Modifiers) -> int:
        """Extra crit chance against an enemy that is slow from the cold."""
        chilled = any(key in target.status.buffs for key in CHILLED)
        return mods.get(mk.BRITTLE) if chilled else 0

    @staticmethod
    def show(mods: Modifiers, crit: bool) -> float:
        """Showy gloves live for the crit."""
        if not mods.has(mk.SHOWY):
            return 1.0
        return 1 + mods.get(mk.SHOWY) / 100 if crit else 1 - SHOWY_LOSS_PCT / 100

    @staticmethod
    def landed(player: Entity, mods: Modifiers) -> None:
        """A weapon hit gives a Studious hero an idea for the next spell."""
        if mods.has(mk.STUDIOUS):
            player.status.buffs["studious"] = 1

    @staticmethod
    def soften(attacker: Entity, damage: int, mods: Modifiers) -> int:
        """A Smouldering cape makes burning enemies hit weaker."""
        share = mods.get(mk.SMOULDERING)
        status = attacker.status
        burning = "burn" in status.dots or "scorched" in status.buffs
        if damage <= 0 or not share or not burning:
            return damage
        return max(1, round(damage * (100 - share) / 100))

    @staticmethod
    def is_festering(target: Entity) -> bool:
        status = target.status
        wounded = any(key in status.dots for key in WOUNDS)
        return bool(status.poison_turns or status.bleed_turns) or wounded
