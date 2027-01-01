"""
Classes or Structs:
    LendTomorrowAbility: Tamsin's second gift, a turn on loan.

Purpose:
    This module gives the hero two actions in a row.
    Five turns later one has to be paid back by standing still.
    It turns a turn that is worth little into one that is worth a life.

Description:
    LendTomorrowAbility only marks the loan and takes no time itself.
    BorrowedTime makes the next action free and writes down the debt.
    No new loan is given while the old one is open.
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


class LendTomorrowAbility(BaseAbility):
    key = c.LEND
    display_name = "Lend Me Tomorrow"
    summary = "A free turn now, one less later."
    cooldown = 30
    description = (
        "Your next action takes no time. Five turns later you have to stand still for one."
    )
    glyph = "LT"
    icon_color = (190, 160, 225)

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (Fact("Paid back in", FactText.turns(c.OWED_TURNS)),)

    def unavailable(self, world: World, player: Entity) -> str | None:
        buffs = player.status.buffs
        owes = player.faith is not None and player.faith.owes_turn
        return "You still owe a turn" if owes or buffs.keys() & {c.LENT, c.OWED} else None

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        player.status.buffs[c.LENT] = 1
        events.append(StatusAppliedEvent(player.eid, c.LEND, 0))
        world.log("Tomorrow is right here, love. She will want it back.")
        return 0
