"""
Classes or Structs:
    SpellEffectRegistry: Lookup from effect step type to the Strategy that resolves it.

Purpose:
    This module wires every effect step type used in spells json to its implementation.
    Spells stay pure data, and the registry is the only place that knows the step classes.
    Summons are the planned next step type and will be registered here.

Description:
    SpellEffectRegistry builds one instance of each BaseSpellEffect with its collaborators.
    Unknown step types raise at lookup, which content tests catch for every spell.
    To add summons later, write a SummonEffect that creates allied entities and register it here.
"""

from __future__ import annotations

from aog.systems.mana.mana_system import ManaSystem
from aog.systems.spells.effects.base_spell_effect import BaseSpellEffect
from aog.systems.spells.effects.buff_effect import BuffEffect
from aog.systems.spells.effects.chain_effect import ChainEffect
from aog.systems.spells.effects.chill_effect import ChillEffect
from aog.systems.spells.effects.condition_effect import ConditionEffect
from aog.systems.spells.effects.damage_effect import DamageEffect
from aog.systems.spells.effects.detonate_effect import DetonateEffect
from aog.systems.spells.effects.displace_effect import DisplaceEffect
from aog.systems.spells.effects.dot_effect import DotEffect
from aog.systems.spells.effects.drain_effect import DrainEffect
from aog.systems.spells.effects.heal_effect import HealEffect
from aog.systems.spells.effects.restore_mana_effect import RestoreManaEffect
from aog.systems.spells.effects.swap_effect import SwapEffect
from aog.systems.spells.effects.teleport_effect import TeleportEffect
from aog.systems.spells.effects.ward_effect import WardEffect
from aog.systems.spells.effects.zone_effect import ZoneEffect
from aog.systems.spells.spell_harm import SpellHarm
from aog.systems.zones.zone_system import ZoneSystem


class SpellEffectRegistry:
    def __init__(self, harm: SpellHarm, mana: ManaSystem, zones: ZoneSystem) -> None:
        afflictions = harm.afflictions
        effects: list[BaseSpellEffect] = [
            DamageEffect(harm),
            DotEffect(afflictions),
            ConditionEffect(afflictions),
            ChillEffect(afflictions),
            ChainEffect(harm),
            DisplaceEffect(harm, toward=False),
            DisplaceEffect(harm, toward=True),
            SwapEffect(harm),
            DrainEffect(harm),
            WardEffect(),
            HealEffect(harm, "heal_caster", "amount"),
            BuffEffect(),
            RestoreManaEffect(mana),
            TeleportEffect(harm),
            ZoneEffect(zones),
            DetonateEffect(harm),
        ]
        self._by_key = {e.key: e for e in effects}

    def get(self, key: str) -> BaseSpellEffect:
        if key not in self._by_key:
            raise KeyError(f"unknown spell effect {key!r}")
        return self._by_key[key]

    @property
    def keys(self) -> tuple[str, ...]:
        return tuple(self._by_key)
