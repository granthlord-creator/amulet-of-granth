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
from aog.core.types import Point
from aog.ecs.world import World
from aog.events.ability_used_event import AbilityUsedEvent
from aog.events.damage_ticked_event import DamageTickedEvent
from aog.systems.faith.constants import LOUD_NOISE, REPEATED_POWER
from aog.systems.faith.power_memory import ABILITY, PowerMemory
from aog.systems.faith.silence_rules import SilenceRules
from aog.systems.game_rules import GameRules


class UseAbilityCommand(BaseCommand):
    def __init__(self, ability_key: str, *tile: int) -> None:
        super().__init__()
        self.ability_key = str(ability_key)
        self.tile: Point | None = (int(tile[0]), int(tile[1])) if len(tile) >= 2 else None
        self.source: Point | None = (int(tile[2]), int(tile[3])) if len(tile) == 4 else None

    def to_record(self) -> Record:
        return ["ability", self.ability_key, *(self.tile or ()), *(self.source or ())]

    def _is_magic(self, rules: GameRules) -> bool:
        ability = rules.abilities.get(self.ability_key)
        return ability is not None and ability.magic

    def deed(self, world: World, rules: GameRules) -> str:
        ability = rules.abilities.get(self.ability_key)
        if PowerMemory.too_often(world, self.ability_key):
            return REPEATED_POWER
        if ability is None or not ability.loud or self.tile is None:
            return ""
        return "" if SilenceRules.muted(world, self.tile) else LOUD_NOISE

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        registry, player = rules.abilities, world.player
        ability = registry.get(self.ability_key)
        if ability is None or (ability.targeted and self.tile is None):
            return None
        if registry.unavailable(world, player, ability.key, self.tile, self.source) is not None:
            return None
        events.append(AbilityUsedEvent(player.eid, ability.key, self.tile))
        PowerMemory.note(world, ability.key)
        if not rules.footnotes.is_divine(ability.key):
            PowerMemory.remember(world, ABILITY, ability.key, self.tile, self.source)
        blood = registry.spend(world, player, ability)
        if blood:
            events.append(DamageTickedEvent(player.eid, blood, "blood"))
        return registry.activate(world, player, ability, events, self.tile, self.source)
