"""
Classes or Structs:
    DotEffect: Effect step that sets a target burning, rotting, bleeding or poisoned over time.

Purpose:
    This module gives fire, poison and blood spells their lingering damage.
    The damage ticks once per turn and can kill, so slow spells still finish enemies off.
    Stacking venom grows stronger with every hit while other kinds keep the strongest one.

Description:
    DotEffect implements the BaseSpellEffect Strategy on top of AfflictionSystem.apply_dot.
    The power is scaled by the caster's spell scale and lowered by the player's resistances.
    The stack parameter, when non-zero, adds power to an existing effect of the same kind.
"""

from __future__ import annotations

from aog.content.spell_effect_spec import SpellEffectSpec
from aog.ecs.entity import Entity
from aog.systems.echo.echo_rules import EchoRules
from aog.systems.spells.effects.base_spell_effect import BaseSpellEffect
from aog.systems.spells.spell_context import SpellContext
from aog.systems.spells.spell_harm import SpellHarm
from aog.systems.wound_rules import WoundRules


class DotEffect(BaseSpellEffect):
    key = "dot"

    def __init__(self, harm: SpellHarm) -> None:
        self._harm = harm

    def apply(self, ctx: SpellContext, target: Entity, spec: SpellEffectSpec) -> None:
        if spec.num("if_hurt") and not ctx.last_dealt:
            return
        turns = spec.num("turns", 3)
        kind = spec.text("kind", "burn")
        power = EchoRules.dealt(ctx.caster, ctx.scaled(spec.num("power")))
        power = self._harm.lingering(target, kind, power)
        WoundRules.infect(ctx.world, target, kind, ctx.caster)
        self._harm.afflictions.apply_dot(
            target, kind, power, turns, ctx.events, bool(spec.num("stack"))
        )
