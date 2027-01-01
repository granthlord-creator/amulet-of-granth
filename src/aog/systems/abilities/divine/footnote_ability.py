"""
Classes or Structs:
    FootnoteAbility: Ozmund's second gift, which repeats the last power.

Purpose:
    This module lets the hero use the last ability or spell once more.
    It is weaker than the original and costs nothing but the turn.
    What it does depends on what the hero did before, so it is never the same button twice.

Description:
    FootnoteAbility asks FootnoteRules what the repeat would be.
    The rules are handed over after both registries exist, because they need each other.
    The facts name the power that waits, so nobody has to remember it.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.faith import constants as c
from aog.systems.stats_system import StatsSystem

if TYPE_CHECKING:
    from aog.systems.faith.footnote_rules import FootnoteRules


class FootnoteAbility(BaseAbility):
    key = c.FOOTNOTE
    display_name = "Footnote"
    summary = "Repeat your last power."
    cooldown = 30
    description = (
        "Your last ability or spell happens once more at half strength. "
        "It never repeats the gift of a god."
    )
    glyph = "FN"
    icon_color = (122, 69, 184)
    rules: FootnoteRules | None = None

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        title = self.rules.title(player) if self.rules is not None else ""
        return (Fact("Repeats", title or "nothing yet"),)

    def unavailable(self, world: World, player: Entity) -> str | None:
        return self.rules.refusal(world, player) if self.rules is not None else "Not ready"

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert self.rules is not None
        world.log(f"See also: {self.rules.title(player)}.")
        self.rules.repeat(world, player, events)
        return self._stats.move_time(player)
