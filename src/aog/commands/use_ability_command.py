"""
Classes or Structs:
    UseAbilityCommand: Activates a hotbar ability if it is off cooldown.

Purpose:
    This module turns pressing an ability key into a replayable action.
    Abilities share the cooldown rule, so it is enforced here once.
    An ability on cooldown makes the command invalid so no time passes.

Description:
    UseAbilityCommand implements BaseCommand and looks the ability up in the AbilityRegistry.
    It starts the cooldown in the world before running the ability Strategy.
    The ability returns its own time cost, which the base command uses to advance time.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.systems.game_rules import GameRules


class UseAbilityCommand(BaseCommand):
    def __init__(self, ability_key: str) -> None:
        super().__init__()
        self.ability_key = str(ability_key)

    def to_record(self) -> Record:
        return ["ability", self.ability_key]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        ability = rules.abilities.get(self.ability_key)
        if ability is None or world.cooldowns.get(self.ability_key, 0) > 0:
            return None
        world.cooldowns[self.ability_key] = ability.cooldown
        return ability.activate(world, world.player, events)
