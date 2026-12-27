"""
Classes or Structs:
    BuffEffect: Effect step that gives the caster a timed buff such as Stone Ward or haste.

Purpose:
    This module powers the self-buffing earth school and the wind school's haste.
    The buff's stat changes come from the BUFF_BONUSES table read by StatsSystem.
    Monster casters receive the monster version of a buff, such as hasted for haste.

Description:
    BuffEffect implements the BaseSpellEffect Strategy and writes StatusComponent.buffs.
    A buff that is already active is refreshed to the longer of the two durations.
    A StatusAppliedEvent lets the status feedback Observer float the buff's name.
"""

from __future__ import annotations

from aog.content.spell_effect_spec import SpellEffectSpec
from aog.ecs.entity import Entity
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.constants import BUFFS
from aog.systems.spells.effects.base_spell_effect import BaseSpellEffect
from aog.systems.spells.spell_context import SpellContext

MONSTER_BUFF_NAMES: dict[str, str] = {"haste": "hasted"}


class BuffEffect(BaseSpellEffect):
    key = "buff"

    def apply(self, ctx: SpellContext, target: Entity, spec: SpellEffectSpec) -> None:
        caster = ctx.caster
        key = spec.text("key")
        if caster.is_player and key not in BUFFS:
            return
        if not caster.is_player:
            key = MONSTER_BUFF_NAMES.get(key, key)
        turns = spec.num("turns", 10)
        caster.status.buffs[key] = max(caster.status.buffs.get(key, 0), turns)
        ctx.events.append(StatusAppliedEvent(caster.eid, key, turns))
