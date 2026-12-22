"""
Classes or Structs:
    OutgoingDamageRules: Works out how much harder the player hits because of who they are.
    DamageBoost: Frozen multiplier, notes and crit strength for one blow.

Purpose:
    This module holds the race, class and perk rules that boost the player's damage.
    Fury, backstabs, holy bane against undead and hexed targets all multiply together here.
    Keeping them in one place makes their interactions easy to see and to test.

Description:
    OutgoingDamageRules is a Strategy that CombatSystem asks once per player blow or spell.
    It reads DerivedStats, the target's awareness, tags and buffs, and the player's buffs.
    It returns a DamageBoost whose notes, such as "Backstab!", are added to the combat log.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.content import modifier_keys as mk
from aog.content.content_registry import ContentRegistry
from aog.ecs.entity import Entity
from aog.systems.constants import BACKSTAB_CRIT_MULT, HEX_DAMAGE_PCT
from aog.systems.derived_stats import DerivedStats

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
        self, player: Entity, target: Entity, stats: DerivedStats, max_hp: int, weapon: bool
    ) -> DamageBoost:
        mods, notes = stats.mods, []
        factor = max(0.0, 1 + stats.damage_pct / 100)
        if mods.has(mk.FURY) and max_hp > 0:
            missing = max(0, max_hp - player.health.hp) * 100 // max_hp
            factor *= 1 + missing * mods.get(mk.FURY) / 10000
        backstab = weapon and mods.has(mk.BACKSTAB) and self.is_unaware(player, target)
        if backstab:
            factor *= 1 + mods.get(mk.BACKSTAB) / 100
            notes.append("Backstab!")
        if mods.has(mk.HOLY_BANE) and self.is_holy_target(target):
            factor *= mods.pct(mk.HOLY_BANE)
        if "hex" in target.status.buffs:
            factor *= 1 + HEX_DAMAGE_PCT / 100
        return DamageBoost(factor, tuple(notes), backstab)

    def is_holy_target(self, target: Entity) -> bool:
        if target.monster is None:
            return False
        return bool(HOLY_TAGS & set(self._content.monsters[target.monster.kind].tags))

    @staticmethod
    def is_unaware(player: Entity, target: Entity) -> bool:
        return not target.awareness.aware or "ambush" in player.status.buffs
