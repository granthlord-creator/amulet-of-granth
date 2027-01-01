"""
Classes or Structs:
    TemperAbility: Gorrum's second gift, which makes the hero harder with every blow.

Purpose:
    This module turns being hit into Defense.
    It is best in the middle of a crowd and useless against one slow enemy.
    That makes it a decision and not a button for every fight.

Description:
    TemperAbility only starts a buff and clears the count.
    BlessedHide counts the blows and StatsSystem turns them into Defense.
    The Defense has a limit, so no crowd makes the hero untouchable.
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


class TemperAbility(BaseAbility):
    key = c.TEMPER
    display_name = "Temper"
    summary = "Blows make you harder."
    cooldown = 25
    description = "Every blow you take gives you 3 Defense while it lasts, up to 15."
    glyph = "TE"
    icon_color = (255, 138, 46)

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        most = c.TEMPER_DEFENSE * c.TEMPER_MAX
        return (FactText.duration(c.TEMPER_TURNS), Fact("Defense", f"up to +{most}"))

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert player.faith is not None
        player.faith.tempered = 0
        player.status.buffs[c.TEMPER] = c.TEMPER_TURNS
        events.append(StatusAppliedEvent(player.eid, c.TEMPER, c.TEMPER_TURNS))
        world.log("You glow like iron in the fire. Let them hit you.")
        return self._stats.move_time(player)
