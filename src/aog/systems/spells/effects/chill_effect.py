"""
Classes or Structs:
    ChillEffect: Effect step that slows a target and sometimes freezes it solid.

Purpose:
    This module is the heart of the frost school.
    Every chill slows the target, and a separate roll may freeze it for a short while.
    Frozen monsters lose their turns entirely, which makes freezing a strong reward.

Description:
    ChillEffect implements the BaseSpellEffect Strategy on top of AfflictionSystem.chill.
    The freeze chance rolls on the world's seeded random stream, so replays stay identical.
    A short log line tells the player when an enemy freezes.
"""

from __future__ import annotations

from aog.content.spell_effect_spec import SpellEffectSpec
from aog.ecs.entity import Entity
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.spells.effects.base_spell_effect import BaseSpellEffect
from aog.systems.spells.spell_context import SpellContext


class ChillEffect(BaseSpellEffect):
    key = "chill"

    def __init__(self, afflictions: AfflictionSystem) -> None:
        self._afflictions = afflictions

    def apply(self, ctx: SpellContext, target: Entity, spec: SpellEffectSpec) -> None:
        frozen = self._afflictions.chill(
            ctx.world,
            target,
            spec.num("turns", 3),
            spec.num("freeze"),
            spec.num("freeze_turns", 2),
            ctx.events,
        )
        if frozen and not target.is_player:
            ctx.world.log(f"The {target.name} freezes solid!")
