"""
Classes or Structs:
    EchoRules: The numbers that make an Echo weaker than the player it copies.

Purpose:
    This module is the one place to balance how strong an Echo is.
    An Echo has half the player's health, defenses and Stealth, and its blows do half damage.
    A tanky hero therefore leaves a fairly tanky Echo, and a sneaky one leaves a fairly sneaky one.

Description:
    The weaken method returns a copy of DerivedStats with the halved values.
    The dealt method halves final damage, after armour and crits, so nothing is halved twice.
    Both leave the real player and monsters untouched, so callers need no checks of their own.
"""

from __future__ import annotations

from dataclasses import replace

from aog.content import modifier_keys as mk
from aog.ecs.entity import Entity
from aog.systems.derived_stats import DerivedStats

ECHO_POWER_PCT = 50


class EchoRules:
    @staticmethod
    def _share(value: int) -> int:
        """The Echo's part of a value; penalties stay whole."""
        return value * ECHO_POWER_PCT // 100 if value > 0 else value

    @classmethod
    def weaken(cls, stats: DerivedStats) -> DerivedStats:
        kept = stats.mods.has(mk.KEPT_MOMENTS)
        return replace(
            stats,
            max_hp=stats.max_hp if kept else max(1, cls._share(stats.max_hp)),
            defense=cls._share(stats.defense),
            dodge=cls._share(stats.dodge),
            block=cls._share(stats.block),
            stealth=cls._share(stats.stealth),
        )

    @classmethod
    def dealt(cls, attacker: Entity, amount: int) -> int:
        """Damage left when this attacker deals it; a blow that hurt still hurts by one."""
        if not (attacker.is_echo or attacker.faint) or amount <= 0:
            return amount
        return max(1, amount * attacker.echo_pct // 100)

    @staticmethod
    def subject(attacker: Entity) -> str:
        return "Your Echo hits" if attacker.is_echo else "You hit"

    @staticmethod
    def owner(attacker: Entity) -> str:
        return "Your Echo's" if attacker.is_echo else "Your"

    @staticmethod
    def victim(target: Entity) -> str:
        return "your Echo" if target.is_echo else "you"
