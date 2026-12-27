"""
Classes or Structs:
    ExecuteAbility: A huge blow against an enemy that is nearly dead.

Purpose:
    This module lets the Warrior finish what other blows have started.
    It only works below a third of the enemy's health, and then it nearly always kills.
    A kill makes the other abilities ready, so the next enemy can be met at full strength.

Description:
    ExecuteAbility only accepts an adjacent enemy that is weak enough.
    CombatSystem resolves the blow with a multiplier.
    It never readies itself, so it can't chain through a weak crowd.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_targeted_ability import BaseTargetedAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.crafts.constants import EXECUTE_POWER, EXECUTE_SHARE
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, Fact
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview


class ExecuteAbility(BaseTargetedAbility):
    key = "execute"
    display_name = "Execute"
    summary = "Finish an enemy below a third of its health."
    cooldown = 10
    description = (
        "Strikes an enemy below a third of its health. A kill makes your other abilities ready."
    )
    glyph = "EX"
    icon_color = (225, 80, 70)

    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (Fact("Damage", forecast.blow(world, player, EXECUTE_POWER), HARM),)

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if self._weak(world, player) else "Nobody in reach is below a third of health"

    def auto_tile(self, world: World, player: Entity) -> Point | None:
        weak = self._weak(world, player)
        if not weak:
            return None
        return min(weak, key=lambda m: (-m.health.hp, m.eid)).position.point

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        if all(foe.position.point != tile for foe in self._weak(world, player)):
            return TargetPreview(reason="Choose an enemy next to you below a third of its health")
        return TargetPreview(area=(tile,), valid=True, color=self.icon_color)

    def _weak(self, world: World, player: Entity) -> list[Entity]:
        foes = AbilityTargeting.adjacent(world, player)
        return [m for m in foes if m.health.hp * EXECUTE_SHARE < self._stats.max_hp(m)]

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        target = AbilityTargeting.adjacent_at(world, player, tile)
        assert target is not None
        self._combat.player_attack(world, player, target, events, multiplier=EXECUTE_POWER)
        if not target.alive:
            self._ready_the_others(world)
        return self._stats.attack_time(player)

    def _ready_the_others(self, world: World) -> None:
        """Spells keep their own pace; only the class's abilities are readied."""
        spells = world.content.spells
        waiting = [k for k, turns in world.cooldowns.items() if turns and k not in spells]
        for key in waiting:
            if key != self.key:
                world.cooldowns[key] = 0
        if len(waiting) > 1:
            world.log("The kill makes your other abilities ready!")
