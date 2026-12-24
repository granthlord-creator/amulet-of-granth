"""
Classes or Structs:
    ThrowAbility: Throws an enemy across the room, into another one if possible.

Purpose:
    This module lets a Monk use one enemy as a weapon against the next.
    The thrown enemy takes a full blow, and whoever it lands on takes one as well.
    It also makes room, because the thrown enemy has to walk back.

Description:
    ThrowAbility carries out the plan that ThrowPlanner made for the chosen tile.
    Both blows are ordinary attacks of CombatSystem, and StunRules takes the lost turns.
    Trolls, Ogres and bosses are vaulted over, which needs a fresh look around through FovSystem.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_targeted_ability import BaseTargetedAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.crafts.stun_rules import StunRules
from aog.systems.crafts.throw_plan import THROW_RANGE, ThrowPlan, ThrowPlanner
from aog.systems.fov_system import FovSystem
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview

LOST_TURNS = 1


class ThrowAbility(BaseTargetedAbility):
    key = "throw"
    display_name = "Throw"
    summary = "Hurl an enemy up to 3 tiles away."
    cooldown = 6
    description = (
        "Throw: hurl an enemy next to you up to 3 tiles away. "
        "If it lands on another enemy, both are hurt and lose a turn"
    )
    glyph = "TH"
    icon_color = (240, 190, 110)
    max_range = THROW_RANGE + 1

    def __init__(self, combat: CombatSystem, stats: StatsSystem, fov: FovSystem) -> None:
        self._combat = combat
        self._stats = stats
        self._fov = fov

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if AbilityTargeting.adjacent(world, player) else "No enemy in reach"

    def auto_tile(self, world: World, player: Entity) -> Point | None:
        return ThrowPlanner.best_tile(world, player)

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        plan = ThrowPlanner.plan(world, player, tile)
        if isinstance(plan, str):
            return TargetPreview(reason=plan)
        start = plan.thrown.position.point
        return TargetPreview(path=(start, plan.landing), area=(tile,), valid=True)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        plan = ThrowPlanner.plan(world, player, tile)
        assert isinstance(plan, ThrowPlan)
        cost = self._stats.attack_time(player)
        if plan.vault:
            self._move(player, plan.landing, events)
            self._fov.update(world)
            world.log(f"You vault over the {plan.thrown.name}!")
            self._combat.player_attack(world, player, plan.thrown, events)
            return cost
        world.log(f"You throw the {plan.thrown.name}!")
        self._combat.player_attack(world, player, plan.thrown, events)
        if plan.thrown.alive:
            self._move(plan.thrown, plan.landing, events)
        if plan.struck is not None and plan.struck.alive:
            self._combat.player_attack(world, player, plan.struck, events)
            StunRules.stun(self._stats, plan.thrown, LOST_TURNS, events)
            StunRules.stun(self._stats, plan.struck, LOST_TURNS, events)
        return cost

    @staticmethod
    def _move(who: Entity, landing: Point, events: list[BaseEvent]) -> None:
        if who.position.point != landing:
            events.append(EntityMovedEvent(who.eid, *who.position.point))
            who.position.move_to(*landing)
