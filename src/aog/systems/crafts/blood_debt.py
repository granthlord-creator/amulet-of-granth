"""
Classes or Structs:
    BloodDebt: Remembers health paid for spells and gives some of it back.

Purpose:
    This module keeps the account of a Blood Warlock.
    Health paid for power is owed, and cursed enemies that die pay part of it back.
    Wounds from enemies are never healed this way, because only a Vampire heals from blood.

Description:
    BloodDebt is a stateless class whose numbers live in the hero's CraftComponent.
    The curse itself carries the most that its victim can repay, as the third number of its effect.
    A debt is forgotten when the hero pays nothing in blood for DEBT_TURNS turns.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_healed_event import EntityHealedEvent
from aog.systems.crafts.constants import BLOOD_CURSE, DEBT_TURNS

REPAYS = 2


class BloodDebt:
    @staticmethod
    def owe(player: Entity, amount: int) -> None:
        if player.craft is not None and amount > 0:
            player.craft.debt += amount
            player.craft.debt_turns = DEBT_TURNS

    @staticmethod
    def owed(player: Entity) -> int:
        return player.craft.debt if player.craft is not None else 0

    @staticmethod
    def repay(world: World, victim: Entity, events: list[BaseEvent]) -> None:
        """A cursed enemy died, so the hero gets some of the paid health back."""
        curse, player = victim.status.dots.get(BLOOD_CURSE), world.hero
        if curse is None or player.craft is None or not player.alive:
            return
        amount = min(curse[REPAYS], player.craft.debt)
        if amount > 0:
            player.craft.debt -= amount
            player.health.hp += amount
            events.append(EntityHealedEvent(player.eid, amount))
            world.log(f"The {victim.name} pays back {amount} of your blood.")

    @staticmethod
    def tick(player: Entity) -> None:
        craft = player.craft
        if craft is not None and craft.debt_turns > 0:
            craft.debt_turns -= 1
            if craft.debt_turns == 0:
                craft.debt = 0
