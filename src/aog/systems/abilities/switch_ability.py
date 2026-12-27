"""
Classes or Structs:
    SwitchAbility: Changes between the Warrior's two weapon sets in no time.

Purpose:
    This module makes the Warrior a master of weapons.
    Switching is free, and the first hit afterwards surprises the enemy.
    It also decides what the other two buttons do, because they follow the weapons in hand.

Description:
    SwitchAbility asks WeaponSets to swap the hands with the spare set.
    The opening_blow buff waits for the next hit of a weapon, however long that takes.
    The explanation of the button names the weapons that are waiting.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.crafts.constants import FOLLOW_UP_HITS, OPENING
from aog.systems.crafts.weapon_sets import WeaponSets
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.stats_system import StatsSystem


class SwitchAbility(BaseAbility):
    key = "switch"
    display_name = "Switch"
    summary = "Swap weapon sets for free; next hit +50%."
    cooldown = 4
    description = "Swaps to your other weapons in no time. Your next hit deals 50% more damage."
    glyph = "SW"
    icon_color = (235, 200, 120)

    def __init__(self, sets: WeaponSets, stats: StatsSystem) -> None:
        self._sets = sets
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        names = self._sets.names(player)
        return (Fact("Other weapons", names),) if names else ()

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if self._sets.names(player) else "Your second set is empty"

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        names = self._sets.names(player)
        self._sets.swap(player)
        hits = FOLLOW_UP_HITS if self._stats.modifiers.of(player).has(mk.FOLLOW_UP) else 1
        player.status.buffs[OPENING] = hits
        events.append(StatusAppliedEvent(player.eid, OPENING, hits))
        world.log(f"You switch to your {names}.")
        return 0
