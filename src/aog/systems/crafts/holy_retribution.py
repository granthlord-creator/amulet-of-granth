"""
Classes or Structs:
    HolyRetribution: The explosion of an Aegis that has seen pain.

Purpose:
    This module strikes back for everything that hurt a Paladin behind an Aegis.
    The shield remembers the damage, and the blast deals the same amount to enemies nearby.
    A shield that broke reaches one tile further than a shield that faded.

Description:
    GuardRules and StatusSystem mark a waiting blast in the hero's CraftComponent.
    TimeSystem calls release after the monsters acted, so nobody dies in the middle of a blow.
    The damage goes through CombatSystem, which adds the bonus against unholy enemies.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.combat_system import CombatSystem
from aog.systems.crafts.constants import RETRIBUTION
from aog.systems.stats_system import StatsSystem
from aog.world.blast_area import BlastArea


class HolyRetribution:
    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._stats = stats

    @staticmethod
    def power(taken: int, max_hp: int) -> int:
        """The strength of the blast; no amount of pain makes it more than the hero's health."""
        return min(taken, max_hp)

    def release(self, world: World, events: list[BaseEvent]) -> None:
        """Set off the waiting blast of the hero and of an active Echo."""
        for body in world.party():
            craft = body.craft
            if craft is None or not craft.aegis_blast:
                continue
            reach = craft.aegis_blast
            power = self.power(craft.aegis_taken, self._stats.max_hp(body))
            craft.aegis_blast = craft.aegis_taken = 0
            events.append(StatusAppliedEvent(body.eid, RETRIBUTION, reach))
            world.log(f"Holy Retribution! Your Aegis strikes back for {power}.")
            area = BlastArea.square(world.game_map, body.position.point, reach)
            struck = [
                m for m in world.monsters() if world.spotted(m) and m.position.point in area
            ]
            for monster in sorted(struck, key=lambda m: m.eid):
                if monster.alive:
                    self._combat.spell_hit(world, body, monster, power, events)
