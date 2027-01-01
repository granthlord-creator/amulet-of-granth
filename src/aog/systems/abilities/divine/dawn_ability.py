"""
Classes or Structs:
    DawnAbility: Turns the whole floor as bright as day for a while.

Purpose:
    This module is the last gift of Aldren.
    For ten turns the hero sees as far as the walls allow, and the map is laid open.
    The undead in that light burn, and everybody knows where the hero is.

Description:
    DawnAbility only starts the buff and lets everyone notice the hero.
    FovSystem and the map read the buff, and GodTurns burns the undead every turn.
    It works once per floor and never waits.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.monster_noticed_event import MonsterNoticedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.divine.base_last_gift import BaseLastGift
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.faith import constants as c


class DawnAbility(BaseLastGift):
    key = c.DAWN
    display_name = "Dawn"
    summary = "Daylight for the whole floor."
    description = (
        "The whole floor is as bright as day. You see everything, and the undead in sight burn. "
        "Everything sees you too."
    )
    glyph = "DA"
    icon_color = (255, 226, 130)

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        burn = c.DAWN_BURN * self._stats.ability_pct(player) // 100
        return (FactText.duration(c.DAWN_TURNS), Fact("Burn", f"{max(1, burn)} a turn", HARM))

    def _give(self, world: World, player: Entity, events: list[BaseEvent]) -> None:
        player.status.buffs[c.DAWN] = c.DAWN_TURNS
        events.append(StatusAppliedEvent(player.eid, c.DAWN, c.DAWN_TURNS))
        for monster in world.monsters():
            assert monster.monster is not None
            if monster.awareness.aware or monster.monster.boss:
                continue
            monster.monster.pastime.settle()
            monster.awareness.notice(player.position.point)
            events.append(MonsterNoticedEvent(monster.eid))
        world.log("The sun comes up. Down here. Aldren is as surprised as anyone.")
