"""
Classes or Structs:
    OutgoingDamageRules: Works out how much harder the player hits because of who they are.
    DamageBoost: Frozen multiplier, notes and crit strength for one blow.

Purpose:
    This module holds the race, class and perk rules that boost the player's damage.
    Fury, backstabs, opening blows, holy bane and hexed targets all multiply together here.
    Keeping them in one place makes their interactions easy to see and to test.

Description:
    OutgoingDamageRules is a Strategy that CombatSystem asks once per player blow or spell.
    It reads DerivedStats, the target's awareness, tags and buffs, and the player's buffs.
    It returns a DamageBoost whose notes, such as "Backstab!", are added to the combat log.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from aog.content import modifier_keys as mk
from aog.content.content_registry import ContentRegistry
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.constants import (
    BACKSTAB_CRIT_MULT,
    HEX_DAMAGE_PCT,
    OPENING_BLOW_PCT,
)
from aog.systems.crafts.constants import OPENING
from aog.systems.crafts.fury import FuryRules
from aog.systems.crafts.tiger_style import TigerStyle
from aog.systems.derived_stats import DerivedStats
from aog.systems.faith.anvil import Anvil
from aog.systems.faith.foe_watch import FoeWatch
from aog.systems.faith.relic_blows import RelicBlows
from aog.systems.gear_traits.blow_traits import BlowTraits
from aog.systems.gear_traits.constants import IMPATIENT
from aog.systems.gear_traits.setup_traits import SetupTraits
from aog.systems.habits.constants import KINDLED, RINGING
from aog.systems.trinkets.attack_traits import AttackTraits
from aog.systems.trinkets.constants import VENGEFUL

HOLY_TAGS = frozenset({"undead", "cultist"})


@dataclass(frozen=True, slots=True)
class DamageBoost:
    factor: float
    notes: tuple[str, ...]
    backstab: bool

    def crit_mult(self, normal: int) -> int:
        """Percent a crit multiplies this blow by; a backstab is already a huge hit."""
        return BACKSTAB_CRIT_MULT if self.backstab else normal


class OutgoingDamageRules:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def boost(
        self, world: World, player: Entity, target: Entity, stats: DerivedStats, weapon: bool
    ) -> DamageBoost:
        mods, notes = stats.mods, []
        factor = max(0.0, 1 + stats.damage_pct / 100)
        factor *= AttackTraits.factor(world, player, stats, weapon)
        if weapon:
            factor *= BlowTraits.factor(target, stats)
            factor *= SetupTraits.weapon_factor(player, target, mods)
            factor *= TigerStyle.factor(world, player, target, mods)
        factor *= SetupTraits.factor(target, mods)
        factor *= 1 + FuryRules.pct(world, player, stats) / 100
        factor *= 1 + FoeWatch.showman_pct(world, mods) / 100
        factor *= 1 + Anvil.pct(world, player, target) / 100
        factor *= RelicBlows.factor(player, mods)
        backstab = weapon and self.is_backstab(player, target, stats)
        if backstab:
            wary = target.awareness.wary
            factor *= 1 + mods.get(mk.BACKSTAB) / (200 if wary else 100)
            notes.append("Backstab, but it was wary!" if wary else "Backstab!")
        if weapon and OPENING in player.status.buffs:
            factor *= 1 + OPENING_BLOW_PCT / 100
            notes.append("Opening blow!")
        if mods.has(mk.HOLY_BANE) and self.is_holy_target(target):
            factor *= mods.pct(mk.HOLY_BANE)
        if "hex" in target.status.buffs:
            factor *= 1 + HEX_DAMAGE_PCT / 100
        return DamageBoost(factor, tuple(notes), backstab)

    def is_holy_target(self, target: Entity) -> bool:
        if target.monster is None:
            return False
        return bool(HOLY_TAGS & set(self._content.monsters[target.monster.kind].tags))

    @classmethod
    def is_backstab(cls, player: Entity, target: Entity, stats: DerivedStats) -> bool:
        return stats.mods.has(mk.BACKSTAB) and cls.is_unaware(player, target)

    @staticmethod
    def is_unaware(player: Entity, target: Entity) -> bool:
        return not target.awareness.aware or "ambush" in player.status.buffs

    @staticmethod
    def is_crit(
        rng: random.Random, player: Entity, stats: DerivedStats, target: Entity, keen: int = 0
    ) -> bool:
        """Roll for a crit; an Elf who just dodged always finds the opening."""
        keen += SetupTraits.keen(target, stats.mods)
        lucky = rng.random() * 100 < stats.crit + keen
        return lucky or "keen_moment" in player.status.buffs

    @staticmethod
    def spend(player: Entity, target: Entity) -> None:
        """Use up everything that only helps the next hit of a weapon."""
        for key in ("ambush", "hidden", "keen_moment", VENGEFUL, RINGING, IMPATIENT):
            player.status.buffs.pop(key, None)
        target.status.buffs.pop(KINDLED, None)
        opening = player.status.buffs.pop(OPENING, 0)
        if opening > 1:
            player.status.buffs[OPENING] = opening - 1
