"""
Classes or Structs:
    VanishAbility: Halfling racial ability that makes every monster lose track of you.

Purpose:
    This module gives halflings a way to escape or to set up an ambush.
    Every monster forgets where you are, and only an adjacent one can notice you for a while.
    Attacking from hiding counts as a backstab for classes that can backstab.

Description:
    VanishAbility implements the BaseAbility Strategy over every monster's AwarenessComponent.
    It grants the hidden buff, which TimeSystem reads to shrink the notice range to one tile.
    Attacking or casting removes the hidden buff in CombatSystem.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.constants import BUFFS
from aog.systems.stats_system import StatsSystem


class VanishAbility(BaseAbility):
    key = "vanish"
    display_name = "Vanish"
    cooldown = 40
    description = "Vanish: enemies lose you and cannot notice you for 6 turns"
    glyph = "VA"
    icon_color = (110, 120, 140)

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def activate(self, world: World, player: Entity, events: list[BaseEvent]) -> int:
        for monster in world.monsters():
            monster.awareness.forget()
            if monster.monster is not None:
                monster.monster.brain.settle()
        turns = BUFFS["hidden"].turns
        player.status.buffs["hidden"] = turns
        events.append(StatusAppliedEvent(player.eid, "hidden", turns))
        world.log("You slip out of sight.")
        return self._stats.move_time(player)
