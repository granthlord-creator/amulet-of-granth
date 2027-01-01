"""
Classes or Structs:
    RestSystem: Lets the hero spend a Dream Sand to recover completely.

Purpose:
    This module holds the rules of resting.
    Natural healing stops at half health, so a full recovery has to be paid for.
    The price is a Dream Sand, so a rest never costs the hero a rewind.

Description:
    RestSystem is a stateless service held by GameRules and used by RestCommand.
    The refusal method explains why resting is not possible, for the button and the keyboard.
    Dream Sands live in the Timeline, so the caller passes them in and the Timeline takes the price.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_healed_event import EntityHealedEvent
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.mana.mana_system import ManaSystem
from aog.systems.stats_system import StatsSystem


class RestSystem:
    def __init__(self, stats: StatsSystem, mana: ManaSystem) -> None:
        self._stats = stats
        self._mana = mana

    def refusal(self, world: World, dreams: int | None = None) -> str | None:
        """Why the hero can't rest now, or None; leave dreams out to ignore the price."""
        player = world.player
        if self._stats.modifiers.of(player).has(mk.GRUDGING):
            return "Your amulet holds a grudge and won't let you rest"
        if BossRules.fighting(world):
            return "Can't rest in a boss fight"
        if any(world.spotted(monster) for monster in world.monsters()):
            return "Can't rest with an enemy in view"
        if self.suffers(player):
            return "Can't rest while poisoned, bleeding or burning"
        if self.is_fresh(player):
            return "You don't need rest"
        if dreams is not None and dreams <= 0:
            return "No Dream Sand left"
        return None

    @staticmethod
    def suffers(player: Entity) -> bool:
        """Whether something hurts the hero turn after turn."""
        status = player.status
        return bool(status.poison_turns or status.bleed_turns or status.dots)

    def is_fresh(self, player: Entity) -> bool:
        """Whether a rest would change nothing."""
        full_health = player.health.hp >= self._stats.max_hp(player)
        return full_health and self._mana.current(player) >= self._mana.max_mana(player)

    def recover(self, world: World, events: list[BaseEvent]) -> None:
        player = world.player
        healed = self._stats.max_hp(player) - player.health.hp
        if healed > 0:
            player.health.hp += healed
            events.append(EntityHealedEvent(player.eid, healed))
        self._mana.restore(player, self._mana.max_mana(player))
        world.log("You let a Dream Sand run out and rest. Your health and mana are full again.")
