"""
Classes or Structs:
    ShareWoundsAbility: Makes cursed enemies suffer for the hero.

Purpose:
    This module protects the Blood Warlock as long as somebody is cursed.
    Enemies who hit the hero hurt their own friends, or even themselves.
    It needs curses first, so it can't save a hero who is caught off guard.

Description:
    ShareWoundsAbility only sets the share_wounds buff.
    SharedWounds splits every hit on the hero while the buff lasts.
    Poison and bleeding are not shared, because they are already in the hero's blood.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.crafts.constants import SHARE_WOUNDS, SHARE_WOUNDS_TURNS
from aog.systems.crafts.curse_rules import CurseRules
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.stats_system import StatsSystem


class ShareWoundsAbility(BaseAbility):
    key = SHARE_WOUNDS
    display_name = "Share Wounds"
    summary = "Cursed enemies take half your damage."
    cooldown = 20
    hp_cost_pct = 5
    description = "Cursed enemies take half of the damage meant for you, or a quarter of a boss's."
    glyph = "SW"
    icon_color = (220, 60, 90)

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (FactText.duration(SHARE_WOUNDS_TURNS),)

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if CurseRules.cursed(world) else "Nobody is cursed"

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        player.status.buffs[SHARE_WOUNDS] = SHARE_WOUNDS_TURNS
        events.append(StatusAppliedEvent(player.eid, SHARE_WOUNDS, SHARE_WOUNDS_TURNS))
        world.log("Your blood binds the cursed to your pain.")
        return self._stats.move_time(player)
