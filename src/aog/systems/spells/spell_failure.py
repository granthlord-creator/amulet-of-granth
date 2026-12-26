"""
Classes or Structs:
    SpellFailure: Works out and rolls the chance that a player's spell fizzles.

Purpose:
    This module makes powerful magic belong to heroes with the mind for it.
    Every spell needs Intelligence by its tier, and each missing point risks a failure.
    Armour and shields get in the way too, unless the hero is strong enough to carry them.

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
    BURDEN_PER_STRENGTH,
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
        return min(MAX_FAIL_PCT, sum(self._causes(caster, template)))

    def _causes(self, caster: Entity, template: SpellTemplate) -> tuple[int, int]:
        """Percent lost to missing Intelligence, and percent lost to the weight of the gear."""
        stats = self._stats.derive(caster)
        spare = stats.intelligence - self.needed(template)
        ease = stats.strength * BURDEN_PER_STRENGTH + max(0, spare)
        burden = GearProfile.of(caster, self._content).burden
        return max(0, -spare) * FAIL_PCT_PER_POINT, max(0, burden - ease)

    def label(self, caster: Entity, template: SpellTemplate) -> str:
        text = f"Needs {self.needed(template)} Intelligence"
        chance = self.chance(caster, template)
        if not chance:
            return text
        wits, weight = self._causes(caster, template)
        reason = "" if not weight else ", because of your gear" if not wits else ", partly gear"
        return f"{text}: {chance}% chance to fail{reason}"

    def fizzles(
        self, world: World, caster: Entity, template: SpellTemplate, events: list[BaseEvent]
    ) -> bool:
        chance = self.chance(caster, template)
        if chance <= 0 or world.rng.random() * 100 >= chance:
            return False
        events.append(StatusAppliedEvent(caster.eid, FIZZLE, 1))
        wits, weight = self._causes(caster, template)
        blame = "Your gear gets in the way." if weight > wits else "You fumble the words."
        world.log(f"{blame} {template.name} fizzles out.")
        return True
