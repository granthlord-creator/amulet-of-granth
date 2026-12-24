"""
Classes or Structs:
    RallyAbility: Human racial ability that shakes off poison, bleeding and sloth.

Purpose:
    This module gives humans their once-per-floor recovery.
    It clears the lingering effects that wear a character down between fights.
    A small heal on top makes it worth using even when nothing is wrong.

Description:
    RallyAbility implements the BaseAbility Strategy with one use per floor.
    It clears poison, bleeding and the sloth buff from the StatusComponent.
    The heal goes through CombatSystem so it raises the same healing event as everything else.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.stats_system import StatsSystem

RALLY_HEAL_PCT = 15


class RallyAbility(BaseAbility):
    key = "rally"
    display_name = "Rally"
    per_floor = 1
    description = "Rally: clear poison, bleeding and sloth, heal 15% (once per floor)"
    glyph = "RA"
    icon_color = (240, 200, 90)

    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._stats = stats

    def activate(self, world: World, player: Entity, events: list[BaseEvent]) -> int:
        status = player.status
        status.clear_poison()
        status.clear_bleed()
        status.buffs.pop("sloth", None)
        status.buffs.pop("weakened", None)
        heal = max(1, self._stats.max_hp(player) * RALLY_HEAL_PCT // 100)
        self._combat.heal(player, heal, events)
        world.log("You rally! Your head clears.")
        return self._stats.move_time(player)
