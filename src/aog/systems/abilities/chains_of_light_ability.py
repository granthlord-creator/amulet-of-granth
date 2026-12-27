"""
Classes or Structs:
    ChainsOfLightAbility: Chains every enemy on Holy Ground to it.

Purpose:
    This module turns a blessed floor from a place to avoid into a trap.
    Enemies who already stand on it can't walk away from the burning for some turns.
    It does nothing for enemies outside, so the Paladin has to bring them in first.

Description:
    ChainsOfLightAbility puts the chained condition on the monsters through AfflictionSystem.
    LightChains stops their steps at the edge of the ground.
    Bosses tear themselves loose after a single turn.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.crafts.constants import CHAIN_BOSS_TURNS, CHAIN_TURNS, CHAINED, HOLY_COLOR
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.guard_rules import GuardRules


class ChainsOfLightAbility(BaseAbility):
    key = "chains_of_light"
    display_name = "Chains of Light"
    summary = "Enemies can't leave your Holy Ground."
    cooldown = 15
    description = "Enemies on Holy Ground can't leave it."
    glyph = "CL"
    icon_color = HOLY_COLOR

    def __init__(self, stats: StatsSystem, afflictions: AfflictionSystem) -> None:
        self._stats = stats
        self._afflictions = afflictions

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (FactText.duration(CHAIN_TURNS, CHAIN_BOSS_TURNS),)

    @staticmethod
    def _caught(world: World) -> list[Entity]:
        return [
            m for m in world.monsters() if world.spotted(m) and GuardRules.on_holy_ground(world, m)
        ]

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if self._caught(world) else "No enemy on Holy Ground"

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        for monster in self._caught(world):
            turns = CHAIN_BOSS_TURNS if BossRules.is_boss(monster) else CHAIN_TURNS
            self._afflictions.apply_condition(monster, CHAINED, turns, events)
            monster.awareness.notice(player.position.point)
        world.log("Chains of light rise from the ground!")
        return self._stats.move_time(player)
