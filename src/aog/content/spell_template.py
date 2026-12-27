"""
Classes or Structs:
    SpellTemplate: Frozen description of one spell of the seven schools or a duo spell.

Purpose:
    This module describes every spell once so players, tomes and monsters share the definition.
    Costs, cooldowns, range, delivery and the list of effect steps all live in one record.
    Adding a spell is therefore a new entry in spells json rather than a new class.

Description:
    SpellTemplate is a frozen slotted dataclass whose shape says what the aimed tile means.
    A monster_cooldown of zero means that monsters wait as long as the hero does.
    Effects hit each victim, ground steps act once on the aimed area and self steps on the caster.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.content.spell_effect_spec import SpellEffectSpec
from aog.core.types import Color

INSTANT = "instant"
PROJECTILE = "projectile"
SELF_SHAPES = frozenset({"self", "self_area"})


@dataclass(frozen=True, slots=True)
class SpellTemplate:
    key: str
    name: str
    schools: tuple[str, ...]
    delivery: str
    shape: str
    desc: str
    color: Color
    glyph: str
    range: int = 7
    radius: int = 0
    intelligence: int = 0
    mana: int = 0
    hp_cost: int = 0
    cooldown: int = 0
    monster_cooldown: int = 0
    speed: int = 4
    pierce: bool = False
    burst: int = 0
    style: str = "bolt"
    tier: int = 1
    requires: str = ""
    monster_only: bool = False
    effects: tuple[SpellEffectSpec, ...] = ()
    ground: tuple[SpellEffectSpec, ...] = ()
    self_effects: tuple[SpellEffectSpec, ...] = ()

    @property
    def is_duo(self) -> bool:
        return len(self.schools) >= 2

    @property
    def is_self_cast(self) -> bool:
        return self.delivery == INSTANT and self.shape in SELF_SHAPES

    @property
    def is_projectile(self) -> bool:
        return self.delivery == PROJECTILE
