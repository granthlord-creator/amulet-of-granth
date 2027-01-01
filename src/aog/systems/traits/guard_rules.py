"""
Classes or Structs:
    GuardRules: Softens blows and spells with guards, holy ground and absorbing shields.

Purpose:
    This module protects the player without healing, which potions are meant to do.
    Brace and blessed floor take a share off every hit, and a shield soaks damage until it breaks.
    An Aegis also remembers the pain, because it strikes back when it ends.

Description:
    GuardRules is a stateless rule Strategy shared by the combat and affliction systems.
    Percentages from GUARD_BUFFS and Holy Ground apply first, then the ward points of the hero.
    Poison, burning and bleeding already in the body are not softened by any of this.
"""

from __future__ import annotations

from aog.systems.faith.constants import OVATION
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.constants import GUARD_BUFFS, HOLY_GROUND_GUARD_PCT
from aog.systems.crafts.constants import BROKEN_REACH, HOLY_GROUNDS

WARD = "ward"


class GuardRules:
    @staticmethod
    def steady(player: Entity) -> bool:
        """Nothing can push, pull or stun a braced Warrior or a hero under applause."""
        return "brace_firm" in player.status.buffs or OVATION in player.status.buffs

    @staticmethod
    def on_holy_ground(world: World, player: Entity) -> bool:
        point = player.position.point
        return any(z.effect_key in HOLY_GROUNDS and z.covers(point) for z in world.zones)

    @classmethod
    def soften(cls, world: World, player: Entity, damage: int) -> int:
        """What is left of a hit on the player; spends shield points."""
        if damage <= 0:
            return 0
        status = player.status
        for key, pct in GUARD_BUFFS.items():
            if key in status.buffs:
                damage = max(1, round(damage * (100 - pct) / 100))
        if cls.on_holy_ground(world, player):
            damage = max(1, round(damage * (100 - HOLY_GROUND_GUARD_PCT) / 100))
        craft = player.craft
        if craft is not None and craft.aegis_up:
            craft.aegis_taken += damage
        absorbed = min(status.ward, damage)
        if absorbed:
            status.ward -= absorbed
            world.log(f"Your shield absorbs {absorbed}.")
            if status.ward == 0:
                status.clear_ward()
                if craft is not None:
                    craft.end_aegis(BROKEN_REACH)
                world.log("Your shield breaks.")
        return damage - absorbed

    @staticmethod
    def raise_ward(player: Entity, amount: int, turns: int, events: list[BaseEvent]) -> None:
        """Give a shield; a weaker one never replaces a stronger one."""
        status = player.status
        status.ward = max(status.ward, amount)
        status.ward_turns = max(status.ward_turns, turns)
        events.append(StatusAppliedEvent(player.eid, WARD, status.ward))
