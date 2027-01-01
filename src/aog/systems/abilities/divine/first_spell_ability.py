"""
Classes or Structs:
    FirstSpellAbility: Stops the recharging of everything for three turns.

Purpose:
    This module is the last gift of Ozmund.
    For three turns nothing the hero uses has to recharge.
    Mana and blood still have to be paid, which keeps it from being endless.

Description:
    FirstSpellAbility only starts the buff.
    RelicPace reads it whenever a waiting time would begin.
    It works once per floor and never waits.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.divine.base_last_gift import BaseLastGift
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.faith import constants as c


class FirstSpellAbility(BaseLastGift):
    key = c.FIRST_SPELL
    display_name = "The First Spell"
    summary = "Nothing recharges for 3 turns."
    description = (
        "For a few turns, your abilities and spells are ready again as soon as you used them."
    )
    glyph = "1S"
    icon_color = (170, 190, 255)

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (FactText.duration(c.FIRST_SPELL_TURNS),)

    def _give(self, world: World, player: Entity, events: list[BaseEvent]) -> None:
        player.status.buffs[c.FIRST_SPELL] = c.FIRST_SPELL_TURNS + 1
        events.append(StatusAppliedEvent(player.eid, c.FIRST_SPELL, c.FIRST_SPELL_TURNS))
        world.log("And then the light... YES. That was it. Quick, before he forgets!")
