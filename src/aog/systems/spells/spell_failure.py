"""
Classes or Structs:
    SpellFailure: Works out and rolls the chance that a player's spell fizzles.

Purpose:
    This module makes powerful magic belong to heroes with the mind for it.
    Every spell needs Intelligence by its tier, and each missing point risks a failure.
    Heavy armour gets in the way of casting and adds to the risk.

Description:
    SpellFailure is a rule Strategy used by SpellRegistry before a paid spell takes effect.
    A failed cast still spends the turn and the price, and publishes a fizzle status event.
    The seeded world stream is only rolled when there is a risk, so safe casts stay unchanged.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.content.spell_template import SpellTemplate
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.spells.constants import (
    FAIL_PCT_PER_HEAVY,
    FAIL_PCT_PER_POINT,
    FIZZLE,
    MAX_FAIL_PCT,
    TIER_INTELLIGENCE,
)
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.gear_profile import GearProfile


class SpellFailure:
    def __init__(self, content: ContentRegistry, stats: StatsSystem) -> None:
        self._content = content
        self._stats = stats

    @staticmethod
    def needed(template: SpellTemplate) -> int:
        """Intelligence at which the spell no longer fails for lack of wits."""
        return TIER_INTELLIGENCE.get(template.tier, max(TIER_INTELLIGENCE.values()))

    def chance(self, caster: Entity, template: SpellTemplate) -> int:
        """Percent chance to fail; monsters never do."""
        if not caster.is_player:
            return 0
        missing = max(0, self.needed(template) - self._stats.derive(caster).intelligence)
        heavy = GearProfile.of(caster, self._content).heavy_pieces
        return min(MAX_FAIL_PCT, missing * FAIL_PCT_PER_POINT + heavy * FAIL_PCT_PER_HEAVY)

    def label(self, caster: Entity, template: SpellTemplate) -> str:
        text = f"Needs {self.needed(template)} Intelligence"
        chance = self.chance(caster, template)
        return f"{text}: {chance}% chance to fail" if chance else text

    def fizzles(
        self, world: World, caster: Entity, template: SpellTemplate, events: list[BaseEvent]
    ) -> bool:
        chance = self.chance(caster, template)
        if chance <= 0 or world.rng.random() * 100 >= chance:
            return False
        events.append(StatusAppliedEvent(caster.eid, FIZZLE, 1))
        world.log(f"You fumble the words. {template.name} fizzles out.")
        return True
