"""
Classes or Structs:
    SupperAbility: Veshka's first gift, a slow and filling meal.

Purpose:
    This module lets the hero heal over several turns.
    Being slow meanwhile makes it a plan for before or after a fight.
    Poison and bleeding don't stop it, because Veshka insists.

Description:
    SupperAbility only sets two buffs.
    GodTurns heals the hero while the meal lasts.
    The slowness is the same one that potions and webs cause.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.faith import constants as c
from aog.systems.stats_system import StatsSystem


class SupperAbility(BaseAbility):
    key = c.SUPPER
    display_name = "Supper"
    summary = "Heal slowly while you eat."
    cooldown = 30
    description = "Heals a quarter of your health over a few turns. You are slowed while you eat."
    glyph = "SU"
    icon_color = (143, 224, 90)

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        healed = self._stats.max_hp(player) * c.SUPPER_PCT // 100
        return (Fact("Heals", str(healed)), FactText.duration(c.SUPPER_TURNS))

    def unavailable(self, world: World, player: Entity) -> str | None:
        return "You aren't hungry" if player.health.hp >= self._stats.max_hp(player) else None

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        buffs = player.status.buffs
        buffs[c.SUPPER] = c.SUPPER_TURNS
        buffs["sloth"] = max(c.SUPPER_TURNS, buffs.get("sloth", 0))
        events.append(StatusAppliedEvent(player.eid, c.SUPPER, c.SUPPER_TURNS))
        world.log("A table, a bowl and a spoon. You don't run after a meal.")
        return self._stats.move_time(player)
