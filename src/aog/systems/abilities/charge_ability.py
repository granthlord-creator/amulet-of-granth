"""
Classes or Structs:
    ChargeAbility: Minotaur racial ability that rushes an enemy and gores it.

Purpose:
    This module lets the minotaur close distance in a single action.
    The charge ends beside the nearest visible enemy that is not already adjacent.
    The goring blow that follows hits harder than a normal attack.

Description:
    ChargeAbility implements the BaseAbility Strategy using AbilityTargeting for the landing tile.
    The landing tile is on the near side of the target so the charge never passes through it.
    It moves the player, recomputes the field of view and attacks through CombatSystem.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.fov_system import FovSystem
from aog.systems.stats_system import StatsSystem

CHARGE_RANGE = 5
CHARGE_MULTIPLIER = 1.5


class ChargeAbility(BaseAbility):
    key = "charge"
    display_name = "Charge"
    cooldown = 10
    description = "Charge: rush the nearest enemy up to 5 tiles away and gore it"
    glyph = "CH"
    icon_color = (190, 120, 70)

    def __init__(self, combat: CombatSystem, fov: FovSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._fov = fov
        self._stats = stats

    def _plan(self, world: World, player: Entity) -> tuple[Entity, Point] | None:
        target = AbilityTargeting.nearest_visible(world, player, CHARGE_RANGE, min_range=2)
        if target is None:
            return None
        landing = AbilityTargeting.landing_beside(world, player, target, behind=False)
        return None if landing is None else (target, landing)

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if self._plan(world, player) else "No enemy to charge"

    def activate(self, world: World, player: Entity, events: list[BaseEvent]) -> int:
        plan = self._plan(world, player)
        assert plan is not None
        target, landing = plan
        position = player.position
        events.append(EntityMovedEvent(player.eid, position.x, position.y))
        position.move_to(*landing)
        self._fov.update(world)
        world.log(f"You charge the {target.name}!")
        self._combat.player_attack(world, player, target, events, CHARGE_MULTIPLIER)
        return self._stats.attack_time(player)
