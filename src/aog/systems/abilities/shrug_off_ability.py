"""
Classes or Structs:
    ShrugOffAbility: Throws off everything that slows, holds or poisons the hero.

Purpose:
    This module keeps the Berserker moving when an enemy tries to stop them.
    It can be used after the trouble has come, or just before it does.
    A Berserker who can't reach anybody is no danger, so this is their only defence.

Description:
    ShrugOffAbility clears the StatusComponent through ShrugOff and gives the hero a buff.
    While the buff lasts, the affliction and combat rules skip the same effects.
    It costs the time of a normal step, at the speed the hero has once free.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.constants import BUFFS
from aog.systems.crafts.shrug_off import SHRUG_OFF, ShrugOff
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.stats_system import StatsSystem


class ShrugOffAbility(BaseAbility):
    key = SHRUG_OFF
    display_name = "Shrug Off"
    summary = "Lose slows, roots and poison."
    cooldown = 20
    description = (
        "Throws off stuns, slows, roots and poison, and ignores new ones for a duration."
    )
    glyph = "SO"
    icon_color = (240, 184, 144)

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (FactText.duration(BUFFS[SHRUG_OFF].turns),)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        ShrugOff.free(player)
        turns = BUFFS[SHRUG_OFF].turns
        player.status.buffs[SHRUG_OFF] = turns
        events.append(StatusAppliedEvent(player.eid, SHRUG_OFF, turns))
        world.log("You shake it all off!")
        return self._stats.move_time(player)
