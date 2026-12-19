"""
Classes or Structs:
    SpellHarm: Routes spell damage and healing for player and monster casters alike.

Purpose:
    This module hides the difference between a player casting at monsters and a monster casting.
    Player spells go through CombatSystem so traits, experience and kill effects all apply.
    Monster spells use raw AfflictionSystem harm on the player, and either side may heal itself.

Description:
    SpellHarm is a small Facade over CombatSystem, AfflictionSystem, StatsSystem and FovSystem.
    Enemies are always listed in entity id order, which keeps every spell deterministic.
    The scale method turns Intelligence and level, or monster depth, into a power percentage.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_healed_event import EntityHealedEvent
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.combat_system import CombatSystem
from aog.systems.fov_system import FovSystem
from aog.systems.spells.constants import (
    MONSTER_SCALE_PER_FLOOR,
    SCALE_BASE,
    SCALE_PER_INT,
    SCALE_PER_LEVEL,
)
from aog.systems.spells.spell_context import SpellContext
from aog.systems.stats_system import StatsSystem


class SpellHarm:
    def __init__(
        self,
        combat: CombatSystem,
        afflictions: AfflictionSystem,
        stats: StatsSystem,
        fov: FovSystem,
    ) -> None:
        self.combat = combat
        self.afflictions = afflictions
        self.stats = stats
        self.fov = fov

    def scale(self, world: World, caster: Entity) -> int:
        if caster.is_player and caster.progression is not None:
            intelligence = self.stats.derive(caster).intelligence
            level = caster.progression.level
            return SCALE_BASE + SCALE_PER_INT * intelligence + SCALE_PER_LEVEL * (level - 1)
        return SCALE_BASE + MONSTER_SCALE_PER_FLOOR * max(0, world.floor - 1)

    @staticmethod
    def enemies(world: World, caster: Entity) -> list[Entity]:
        if caster.is_player:
            return sorted(world.monsters(), key=lambda m: m.eid)
        return [world.player] if world.player.alive else []

    @staticmethod
    def is_enemy(caster: Entity, target: Entity) -> bool:
        return target.alive and target.is_player != caster.is_player

    def damage(self, ctx: SpellContext, victim: Entity, amount: int) -> int:
        world, caster = ctx.world, ctx.caster
        if not victim.alive or amount <= 0:
            return 0
        if caster.is_player and not victim.is_player:
            dealt = self.combat.spell_hit(world, caster, victim, amount, ctx.events)
            world.log(f"Your {ctx.template.name} hits the {victim.name} for {dealt}.")
        else:
            dealt = self.afflictions.harm(world, caster, victim, amount, ctx.events)
            world.log(f"The {caster.name}'s {ctx.template.name} hits you for {dealt}.")
        ctx.dealt += dealt
        return dealt

    def heal(self, world: World, entity: Entity, amount: int, events: list[BaseEvent]) -> int:
        if not entity.alive or amount <= 0:
            return 0
        if entity.is_player:
            return self.combat.heal(entity, amount, events)
        healed = max(0, min(amount, entity.health.base_max_hp - entity.health.hp))
        if healed:
            entity.health.hp += healed
            events.append(EntityHealedEvent(entity.eid, healed))
        return healed

    def moved(self, world: World, entity: Entity) -> None:
        """Refresh sight after the player was moved by a spell."""
        if entity.is_player:
            self.fov.update(world)
