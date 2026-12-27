"""
Classes or Structs:
    SpellZoneEffect: Zone effect that repeats a spell's nested zone steps every turn.

Purpose:
    This module makes Fetid Hands crawl, Pyre burn and Blizzard rage turn after turn.
    One zone effect serves every spell, because the steps come from the spell's data.
    Zones cast by monsters hurt only the player, and zones cast by the player spare the player.

Description:
    SpellZoneEffect implements the BaseZoneEffect Strategy under the ZONE_EFFECT key.
    The zone stores the spell key and the caster's spell scale captured at casting time.
    Each tick resolves the first zone step's nested effects through the SpellExecutor.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World
from aog.systems.crafts.shield_of_faith import ShieldOfFaith
from aog.systems.spells.constants import ZONE_EFFECT
from aog.systems.spells.spell_executor import SpellExecutor
from aog.systems.stats_system import StatsSystem
from aog.systems.zones.base_zone_effect import BaseZoneEffect

CLINGING = frozenset({"condition", "chill"})


class SpellZoneEffect(BaseZoneEffect):
    key = ZONE_EFFECT

    def __init__(
        self, content: ContentRegistry, executor: SpellExecutor, stats: StatsSystem
    ) -> None:
        self._content = content
        self._stats = stats
        self._executor = executor

    def on_tick(
        self, world: World, zone: GroundZone, victim: Entity, events: list[BaseEvent]
    ) -> None:
        template = self._content.spells.get(str(zone.data.get("spell", "")))
        caster = world.actor(zone.owner_eid)
        if template is None or caster is None:
            return
        step = next((s for s in template.ground if s.type == "zone"), None)
        if step is None:
            return
        if ShieldOfFaith.holds_back(
            world, caster.position.point, caster, victim, template.name, events
        ):
            return
        ctx = self._executor.context(
            world, caster, template, zone.power, victim.position.point, events, zone.tiles
        )
        effects = step.effects
        if self._stats.modifiers.of(victim).has(mk.SURE_FOOTED):
            effects = tuple(e for e in effects if e.type not in CLINGING)
        self._executor.touch(ctx, victim)
        self._executor.run_steps(ctx, victim, effects)
