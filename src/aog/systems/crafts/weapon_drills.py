"""
Classes or Structs:
    WeaponDrills: What Rhythm and Sunder add to a Warrior's Cleave and Shield Bash.

Purpose:
    This module holds the two upgrades that Cleave and Shield Bash share.
    Sunder breaks the armour of whoever was struck, and Rhythm makes Switch ready again.
    Both abilities call it, so an upgrade never has to be written twice.

Description:
    WeaponDrills asks the ModifierSystem which of the upgrades the hero has learned.
    The sundered buff halves the Defense that the StatsSystem reports for a monster.
    A hero without the upgrades passes through without any change.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.constants import MONSTER_BUFFS
from aog.systems.crafts.constants import SUNDERED
from aog.systems.stats_system import StatsSystem

SWITCH = "switch"


class WeaponDrills:
    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def sunder(self, player: Entity, target: Entity, events: list[BaseEvent]) -> None:
        """Break the armour of an enemy that has some and survived the blow."""
        if not target.alive or target.monster is None or target.combat.base_defense <= 0:
            return
        if self._stats.modifiers.of(player).has(mk.SUNDER):
            turns = MONSTER_BUFFS[SUNDERED].turns
            target.status.buffs[SUNDERED] = turns
            events.append(StatusAppliedEvent(target.eid, SUNDERED, turns))

    def keep_rhythm(self, world: World, player: Entity) -> None:
        if world.cooldowns.get(SWITCH, 0) and self._stats.modifiers.of(player).has(mk.RHYTHM):
            world.cooldowns[SWITCH] = 0
            world.log("You keep the rhythm. Switch is ready!")
