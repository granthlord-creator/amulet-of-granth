"""
Classes or Structs:
    TraitStatRules: Turns modifiers, gear kinds and buffs into stat adjustments.

Purpose:
    This module holds every race, class and perk rule that changes a derived stat.
    Heavy armour dodge, stone skin, martial arts, rage and the rest all live together here.
    StatsSystem stays a plain adder of gear numbers while this file explains the traits.

Description:
    TraitStatRules is a short-lived Strategy object built once per derive call.
    It reads a Modifiers table, a GearProfile, the character level and the active buffs.
    Each method returns one adjustment or final value that StatsSystem plugs into DerivedStats.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.systems.constants import (
    BASE_CRIT_MULT,
    ELVEN_GRACE_DODGE,
    HEAVY_STEALTH_PENALTY,
    IRON_WILL_DEFENSE,
    MARTIAL_ATTACK_TIME,
    MARTIAL_BASE,
    MARTIAL_DODGE,
    MARTIAL_SPEED,
    MAX_STEALTH,
    MIN_STEALTH,
    RAGE_DAMAGE_PCT,
    RAGE_DEFENSE,
    STONE_SKIN_BASE,
    STONE_SKIN_LEVELS,
)
from aog.systems.traits.gear_profile import GearProfile
from aog.systems.traits.modifiers import Modifiers


class TraitStatRules:
    def __init__(
        self, mods: Modifiers, gear: GearProfile, level: int, buffs: dict[str, int]
    ) -> None:
        self._mods = mods
        self._gear = gear
        self._level = level
        self._buffs = buffs
        self.martial = mods.has(mk.MARTIAL_ARTS) and gear.allows_martial_arts()

    def martial_weapon(self) -> int:
        return MARTIAL_BASE + self._level // 2 + self._mods.get(mk.MARTIAL_ARTS)

    @staticmethod
    def martial_attack_time() -> int:
        return MARTIAL_ATTACK_TIME

    def two_hand_damage(self, phys: int) -> int:
        if not self._gear.two_handed:
            return phys
        keep = max(0, 100 - self._mods.get(mk.TWO_HAND_PENALTY))
        return max(1, phys * keep // 100)

    def speed(self) -> int:
        return MARTIAL_SPEED if self.martial else 0

    def max_hp(self, base: int) -> int:
        return int(base * self._mods.pct(mk.MAX_HP_PCT))

    def defense(self) -> int:
        bonus = self._mods.get(mk.DEFENSE)
        if self._mods.has(mk.STONE_SKIN):
            stone = STONE_SKIN_BASE + self._level // STONE_SKIN_LEVELS
            bonus += stone * self._mods.get(mk.STONE_SKIN)
        if "iron_will" in self._buffs:
            bonus += IRON_WILL_DEFENSE
        if "rage" in self._buffs:
            bonus -= RAGE_DEFENSE
        return bonus

    def dodge(self, base: int) -> int:
        dodge = base + self._mods.get(mk.DODGE) + (MARTIAL_DODGE if self.martial else 0)
        dodge -= self._gear.heavy_pieces * self._mods.get(mk.HEAVY_DODGE_PENALTY)
        if "elven_grace" in self._buffs:
            dodge += ELVEN_GRACE_DODGE
        return max(0, dodge)

    def crit(self) -> int:
        return self._mods.get(mk.CRIT)

    def crit_mult(self) -> int:
        return BASE_CRIT_MULT + self._mods.get(mk.CRIT_DAMAGE_PCT)

    def block(self) -> int:
        return self._mods.get(mk.BLOCK) if self._gear.shield else 0

    def damage_pct(self) -> int:
        bonus = self._mods.get(mk.DAMAGE_PCT)
        return bonus + (RAGE_DAMAGE_PCT if "rage" in self._buffs else 0)

    def elemental(self, gear: int) -> int:
        """Elemental damage of worn gear, raised by elemental talents."""
        return max(0, gear * (100 + self._mods.get(mk.ELEMENTAL_PCT)) // 100)

    def stealth(self, dexterity: int, gear: int) -> int:
        """Below zero for loud heroes, so quiet gear must first pay off that debt."""
        total = dexterity + gear + self._mods.get(mk.STEALTH)
        total -= self._gear.heavy_pieces * HEAVY_STEALTH_PENALTY
        return min(MAX_STEALTH, max(MIN_STEALTH, total))

    def sand(self) -> int:
        return self._mods.get(mk.SAND)

    def lifesteal(self) -> int:
        return self._mods.get(mk.LIFESTEAL)

    def thorns(self) -> int:
        return self._mods.get(mk.THORNS)

    def regen(self) -> int:
        return self._mods.get(mk.REGEN)

    def procs(self, gear_procs: list[str]) -> tuple[str, ...]:
        procs = list(gear_procs)
        venomous = self._mods.has(mk.VENOM_BITE) or "poisoned_blade" in self._buffs
        if venomous and "venom" not in procs:
            procs.append("venom")
        return tuple(procs)
