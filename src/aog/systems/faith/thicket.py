"""
Classes or Structs:
    Thicket: Hurts whoever pushes through Veshka's hedge.

Purpose:
    This module makes each step into the hedge cost blood.
    It hurts the hero as well, because Veshka has no favourites.
    A hedge is a place to stand behind, not a trap to forget about.

Description:
    Thicket is one of the FloorTraps for enemies, and BaseCommand asks it about the hero.
    Damage is lowered by Defense and then bleeding is added.
    Bosses are not exempt, since nobody has to walk through.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.damage_ticked_event import DamageTickedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.constants import BLEED_MAX_STACKS, BLEED_TURNS
from aog.systems.death_system import DeathSystem
from aog.systems.defense_rules import DefenseRules
from aog.systems.faith.constants import THICKET, THICKET_BLEED
from aog.systems.stats_system import StatsSystem
from aog.systems.wound_rules import WoundRules


class Thicket:
    def __init__(self, stats: StatsSystem, death: DeathSystem) -> None:
        self._stats = stats
        self._death = death

    def crossed(
        self, world: World, creature: Entity, start: Point, events: list[BaseEvent]
    ) -> None:
        """Settle one action of a creature that began it on the start tile."""
        here = creature.position.point
        if here == start or not creature.alive:
            return
        hedges = [z for z in world.zones if z.effect_key == THICKET and z.covers(here)]
        if not hedges:
            return
        armor = (
            self._stats.derive(creature).defense
            if creature.is_player
            else self._stats.defense(creature)
        )
        damage = DefenseRules.hit(max(z.power for z in hedges), armor)
        if creature.health.gate:
            damage = min(damage, creature.health.hp - creature.health.gate)
        creature.health.hp -= damage
        status = creature.status
        status.bleed = min(BLEED_MAX_STACKS, status.bleed + THICKET_BLEED)
        status.bleed_turns = BLEED_TURNS
        WoundRules.note(world, creature, damage, None, "Thorns")
        events.append(DamageTickedEvent(creature.eid, damage, THICKET))
        events.append(StatusAppliedEvent(creature.eid, "bleed", status.bleed))
        if creature.health.hp <= 0:
            self._death.kill(world, creature, events)
