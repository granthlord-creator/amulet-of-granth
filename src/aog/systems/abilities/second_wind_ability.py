"""
Classes or Structs:
    SecondWindAbility: Heals the player for a share of maximum health.

Purpose:
    This module gives the player a reliable heal on a long cooldown.
    It restores thirty-five percent of maximum health, capped at full health.
    The twenty-turn cooldown makes it a once-per-fight lifeline.

Description:
    SecondWindAbility implements BaseAbility using the injected StatsSystem.
    It takes as long as a normal move.
    An EntityHealedEvent drives the green particles and number.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_healed_event import EntityHealedEvent
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.stats_system import StatsSystem

HEAL_PERCENT = 35


class SecondWindAbility(BaseAbility):
    key = "second_wind"
    display_name = "Second Wind"
    cooldown = 20
    description = "Second Wind: heal 35%"
    glyph = "SW"

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def activate(self, world: World, player: Entity, events: list[BaseEvent]) -> int:
        max_hp = self._stats.max_hp(player)
        heal = min(max(1, max_hp * HEAL_PERCENT // 100), max_hp - player.health.hp)
        player.health.hp += heal
        events.append(EntityHealedEvent(player.eid, heal))
        world.log(f"Second wind! You recover {heal} HP.")
        return self._stats.move_time(player)
