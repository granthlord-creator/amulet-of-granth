"""
Classes or Structs:
    PoisonPotionEffect: Potion of Poison, a trap potion that poisons the drinker.

Purpose:
    This module punishes drinking unknown potions carelessly.
    It adds a heavy dose of poison for five turns.
    It stacks with poison you already have.

Description:
    PoisonPotionEffect implements BaseItemEffect and changes the player's StatusComponent.
    Poison damage grows by four and the turn counter resets to the standard poison length.
    A StatusAppliedEvent shows the POISONED label.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.afflictions.poison_rules import PoisonRules
from aog.systems.constants import POISON_POTION_DAMAGE, POISON_TURNS
from aog.systems.crafts.shrug_off import ShrugOff
from aog.systems.item_effects.base_item_effect import BaseItemEffect
from aog.systems.wound_rules import WoundRules


class PoisonPotionEffect(BaseItemEffect):
    def apply(
        self, world: World, player: Entity, target: tuple[int, ...], events: list[BaseEvent]
    ) -> None:
        if ShrugOff.ignores(player, "poison"):
            world.log("It was poison, but you shrug it off.")
            return
        player.status.poison = PoisonRules.stack(player.status.poison, POISON_POTION_DAMAGE)
        player.status.poison_turns = POISON_TURNS
        WoundRules.infect(world, player, "poison", player)
        events.append(StatusAppliedEvent(player.eid, "poison", player.status.poison))
        world.log("Ugh! It was poison.")
