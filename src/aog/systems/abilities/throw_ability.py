"""
Classes or Structs:
    ThrowAbility: Throws an enemy across the room, into another one if possible.

Purpose:
    This module lets a Monk use one enemy as a weapon against the next.
    The thrown enemy takes a full blow, and whoever it lands on takes one as well.
    It also makes room, because the thrown enemy has to walk back.

Description:
    ThrowAbility carries out the plan ThrowPlanner made for the chosen enemy and tile.
    Both blows are ordinary attacks of CombatSystem, and StunRules takes the lost turns.
    Trolls, Ogres and bosses are vaulted over, which needs a fresh look around through FovSystem.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_two_step_ability import BaseTwoStepAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.crafts.constants import ROLL_POWER
from aog.systems.crafts.stun_rules import StunRules
from aog.systems.crafts.throw_plan import THROW_RANGE, ThrowPlan, ThrowPlanner
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.fov_system import FovSystem
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview
from aog.world.line_of_fire import LineOfFire

LOST_TURNS = 1


class ThrowAbility(BaseTwoStepAbility):
    key = "throw"
    display_name = "Throw"
    summary = "Hurl an enemy up to 3 tiles away."
    cooldown = 6
    description = (
        "Throws an enemy next to you. If it lands on another, both are hurt and lose a turn."
    )
    glyph = "TH"
    icon_color = (240, 190, 110)
    max_range = THROW_RANGE + 1

    def __init__(self, combat: CombatSystem, stats: StatsSystem, fov: FovSystem) -> None:
        self._combat = combat
        self._stats = stats
        self._fov = fov

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (Fact("Damage", forecast.blow(world, player), HARM),)

    def reach_text(self, player: Entity) -> str:
        return FactText.tiles(THROW_RANGE)

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if AbilityTargeting.adjacent(world, player) else "No enemy in reach"

    def finished(self, world: World, source: Point) -> bool:
        """Somebody too heavy to throw is vaulted over, which needs no landing place."""
        target = world.blocker_at(*source)
        return target is not None and AbilityTargeting.is_heavy(world, target)

    def auto_tile_from(self, world: World, player: Entity, source: Point | None) -> Point | None:
        return ThrowPlanner.best_tile(world, player, source)

    def preview_from(
        self, world: World, player: Entity, tile: Point, source: Point | None
    ) -> TargetPreview:
        plan = ThrowPlanner.plan(world, player, tile, source)
        if isinstance(plan, str):
            return TargetPreview(reason=plan)
        start = plan.thrown.position.point
        bowled = tuple(m.position.point for m in self._bowled(world, player, plan, tile))
        return TargetPreview(path=(start, plan.landing), area=(*bowled, tile), valid=True)

    def _bowled(self, world: World, player: Entity, plan: ThrowPlan, tile: Point) -> list[Entity]:
        """Everyone a Rolling Stone knocks down between the start and the landing."""
        if plan.vault or not self._stats.modifiers.of(player).has(mk.ROLLING_STONE):
            return []
        path = LineOfFire.trace(world.game_map, plan.thrown.position.point, tile, THROW_RANGE)
        met = (world.blocker_at(*step) for step in LineOfFire.until(path, tile))
        return [m for m in met if m and not m.is_player and m not in (plan.thrown, plan.struck)]

    def activate_from(
        self,
        world: World,
        player: Entity,
        events: list[BaseEvent],
        tile: Point,
        source: Point | None,
    ) -> int:
        plan = ThrowPlanner.plan(world, player, tile, source)
        assert isinstance(plan, ThrowPlan)
        cost = self._stats.attack_time(player)
        if plan.vault:
            self._move(player, plan.landing, events)
            self._fov.update(world)
            world.log(f"You vault over the {plan.thrown.name}!")
            self._combat.player_attack(world, player, plan.thrown, events)
            return cost
        world.log(f"You throw the {plan.thrown.name}!")
        bowled = self._bowled(world, player, plan, tile)
        self._combat.player_attack(world, player, plan.thrown, events)
        for monster in bowled:
            self._combat.player_attack(world, player, monster, events, multiplier=ROLL_POWER)
            StunRules.stun(self._stats, monster, LOST_TURNS, events)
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
