"""
Classes or Structs:
    CastSpellCommand: Casts one of the player's spells at a chosen tile.

Purpose:
    This module turns a mouse-aimed spell into a replayable action.
    Saving the spell key and the target tile is enough to replay the cast exactly.
    An impossible cast makes the command invalid so no time passes.

Description:
    CastSpellCommand implements BaseCommand and delegates every rule to the SpellRegistry.
    The registry checks the spellbook and cooldown, then runs the spell Strategy.
    The spell returns its own time cost, which the base command uses to advance time.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.systems.faith.constants import REPEATED_POWER
from aog.systems.faith.power_memory import PowerMemory
from aog.systems.game_rules import GameRules


class CastSpellCommand(BaseCommand):
    def __init__(self, spell_key: str, x: int, y: int) -> None:
        super().__init__()
        self.spell_key = str(spell_key)
        self.x = int(x)
        self.y = int(y)

    def to_record(self) -> Record:
        return ["cast", self.spell_key, self.x, self.y]

    def deed(self, world: World, rules: GameRules) -> str:
        return REPEATED_POWER if PowerMemory.too_often(world, self.spell_key) else ""

    def _is_magic(self, rules: GameRules) -> bool:
        return True

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        return rules.spells.cast(world, world.player, self.spell_key, (self.x, self.y), events)
