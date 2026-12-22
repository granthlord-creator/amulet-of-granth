"""
Classes or Structs:
    GuardRules: Softens blows and spells with untouchable forms, guards and absorbing shields.

Purpose:
    This module protects the player without healing, which potions are meant to do.
    Brace and holy light take a share off every hit, and a shield soaks damage until it breaks.
    Statue Form and Mist Form stop arrows and spells too, not only melee blows.

Description:
    GuardRules is a stateless rule Strategy shared by the combat and affliction systems.
    Percentages from GUARD_BUFFS apply first, then the ward points of the StatusComponent.
    Poison, burning and bleeding already in the body are not softened by any of this.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.constants import GUARD_BUFFS, UNTOUCHABLE_BUFFS

WARD = "ward"


class GuardRules:
    @staticmethod
    def untouchable(player: Entity) -> bool:
        return any(key in player.status.buffs for key in UNTOUCHABLE_BUFFS)

    @classmethod
    def soften(cls, world: World, player: Entity, damage: int) -> int:
        """What is left of a hit on the player; spends shield points."""
        if damage <= 0 or cls.untouchable(player):
            return 0
        status = player.status
        for key, pct in GUARD_BUFFS.items():
            if key in status.buffs:
                damage = max(1, round(damage * (100 - pct) / 100))
        absorbed = min(status.ward, damage)
        if absorbed:
            status.ward -= absorbed
            world.log(f"Your shield absorbs {absorbed}.")
            if status.ward == 0:
                status.clear_ward()
                world.log("Your shield breaks.")
        return damage - absorbed

    @staticmethod
    def raise_ward(player: Entity, amount: int, turns: int, events: list[BaseEvent]) -> None:
        """Give a shield; a weaker one never replaces a stronger one."""
        status = player.status
        status.ward = max(status.ward, amount)
        status.ward_turns = max(status.ward_turns, turns)
        events.append(StatusAppliedEvent(player.eid, WARD, status.ward))
