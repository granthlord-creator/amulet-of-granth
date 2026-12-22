"""
Classes or Structs:
    DotEffect: Effect step that sets a target burning, rotting, bleeding or poisoned over time.

Purpose:
    This module gives fire, poison and blood spells their lingering damage.
    The damage ticks once per turn and can kill, so slow spells still finish enemies off.
    Stacking venom grows stronger with every hit while other kinds keep the strongest one.

Description:
    DotEffect implements the BaseSpellEffect Strategy on top of AfflictionSystem.apply_dot.
    The power is scaled by the caster's spell scale, while the duration is not.
    The stack parameter, when non-zero, adds power to an existing effect of the same kind.
"""

from __future__ import annotations

from aog.content.spell_effect_spec import SpellEffectSpec
from aog.ecs.entity import Entity
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.spells.effects.base_spell_effect import BaseSpellEffect
from aog.systems.spells.spell_context import SpellContext


class DotEffect(BaseSpellEffect):
    key = "dot"

    def __init__(self, afflictions: AfflictionSystem) -> None:
        self._afflictions = afflictions

    def apply(self, ctx: SpellContext, target: Entity, spec: SpellEffectSpec) -> None:
        power = ctx.scaled(spec.num("power"))
        turns = spec.num("turns", 3)
        kind = spec.text("kind", "burn")
        self._afflictions.apply_dot(target, kind, power, turns, ctx.events, bool(spec.num("stack")))
