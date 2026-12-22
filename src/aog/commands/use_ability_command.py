"""
Classes or Structs:
    UseAbilityCommand: Activates one of the player's class or racial abilities.

Purpose:
    This module turns pressing an ability key into a replayable action.
    Cooldowns, uses per floor and blood costs are shared rules, so they are enforced here once.
    An ability that cannot be used makes the command invalid so no time passes.

Description:
    UseAbilityCommand implements BaseCommand and asks the AbilityRegistry whether it may run.
    It pays the shared costs through the registry and then runs the ability Strategy.
    The ability returns its own time cost, which the base command uses to advance time.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.damage_ticked_event import DamageTickedEvent
from aog.systems.game_rules import GameRules


class UseAbilityCommand(BaseCommand):
    def __init__(self, ability_key: str) -> None:
        super().__init__()
        self.ability_key = str(ability_key)

    def to_record(self) -> Record:
        return ["ability", self.ability_key]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        registry, player = rules.abilities, world.player
        ability = registry.get(self.ability_key)
        if ability is None or registry.unavailable(world, player, self.ability_key) is not None:
            return None
        blood = registry.spend(world, player, ability)
        if blood:
            events.append(DamageTickedEvent(player.eid, blood, "blood"))
        return ability.activate(world, player, events)

    def _finish(self, world: World, rules: GameRules) -> None:
        ability = rules.abilities.get(self.ability_key)
        if ability is not None:
            ability.finish(world, world.player)
