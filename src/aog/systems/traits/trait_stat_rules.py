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
    FRAIL_HP_PER_TWO_VIT,
    HP_PER_VIT,
    MARTIAL_ATTACK_TIME,
    MARTIAL_DODGE,
    MARTIAL_SPEED,
    MAX_STEALTH,
    MIN_REGEN_EVERY,
    MIN_STEALTH,
    RAMPAGE_DEFENSE,
    REGEN_EVERY,
    STONE_SKIN_BASE,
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
        return self._mods.get(mk.MARTIAL_ARTS)

    @staticmethod
    def martial_attack_time() -> int:
        return MARTIAL_ATTACK_TIME

    def two_hand_damage(self, phys: int) -> int:
        if not self._gear.two_handed:
            return phys
        for key in (mk.TWO_HAND_PENALTY, mk.TWO_HAND_CLUMSY):
            phys = phys * max(0, 100 - self._mods.get(key)) // 100
        return max(1, phys)

    def weak_arm(self, phys: int) -> int:
        """Melee damage of a hero who only ever trained with the bow."""
        weak = self._mods.get(mk.WEAK_MELEE)
        return max(1, phys * max(0, 100 - weak) // 100) if weak else phys

    def health_from(self, vitality: int) -> int:
        """Health from Vitality; frail heroes get only three quarters of it."""
        if self._mods.has(mk.FRAIL):
            return vitality * FRAIL_HP_PER_TWO_VIT // 2
        return vitality * HP_PER_VIT

    def speed(self) -> int:
        return MARTIAL_SPEED if self.martial else 0

    def max_hp(self, base: int) -> int:
        return int(base * self._mods.pct(mk.MAX_HP_PCT))

    def defense(self) -> int:
        bonus = self._mods.get(mk.DEFENSE)
        if self._mods.has(mk.STONE_SKIN):
            stone = STONE_SKIN_BASE + self._level
            bonus += stone * self._mods.get(mk.STONE_SKIN)
        if "rampage" in self._buffs:
            bonus -= RAMPAGE_DEFENSE
        return bonus

    def dodge(self, base: int) -> int:
        dodge = base + self._mods.get(mk.DODGE) + (MARTIAL_DODGE if self.martial else 0)
        dodge -= self._gear.heavy_pieces * self._mods.get(mk.HEAVY_DODGE_PENALTY)
        return max(0, dodge)

    def crit(self) -> int:
        return self._mods.get(mk.CRIT)

    def crit_mult(self) -> int:
        return BASE_CRIT_MULT + self._mods.get(mk.CRIT_DAMAGE_PCT)

    def block(self) -> int:
        return self._mods.get(mk.BLOCK) if self._gear.shield else 0

    def damage_pct(self) -> int:
        return self._mods.get(mk.DAMAGE_PCT)

    def elemental(self, gear: int) -> int:
        """Elemental damage of worn gear, raised by elemental talents."""
        return max(0, gear * (100 + self._mods.get(mk.ELEMENTAL_PCT)) // 100)

    def stealth(self, dexterity: int, gear: int) -> int:
        """Below zero for loud heroes, so quiet gear must first pay off that debt."""
        total = dexterity + gear + self._mods.get(mk.STEALTH)
        total -= self._gear.noise
        return min(MAX_STEALTH, max(MIN_STEALTH, total))

    def sand(self) -> int:
        return self._mods.get(mk.SAND)

    def lifesteal(self) -> int:
        return self._mods.get(mk.LIFESTEAL)

    def thorns(self) -> int:
        return self._mods.get(mk.THORNS)

    def regen_every(self, gear: int) -> int:
        """Turns between two points of natural healing."""
        pace = (1 + gear + self._mods.get(mk.REGEN)) * (1 + self._mods.get(mk.MENDING))
        return max(MIN_REGEN_EVERY, REGEN_EVERY // pace)

    def procs(self, gear_procs: list[str]) -> tuple[str, ...]:
        procs = list(gear_procs)
        if self._mods.has(mk.VENOM_BITE) and "venom" not in procs:
            procs.append("venom")
        return tuple(procs)
