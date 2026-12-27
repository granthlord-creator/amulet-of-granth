"""
Classes or Structs:
    MemorizeSpellCommand: Puts a known spell on the hotbar or takes it off, a free action.

Purpose:
    This module lets the spellbook screen choose which spells sit on the hotbar.
    Memorizing changes the world, so it must be a command to be saved and replayed.
    It costs no time, so rearranging spells mid-fight is never punished.

Description:
    MemorizeSpellCommand implements BaseCommand with takes_time set to false.
    It delegates to SpellbookComponent.toggle_memorized, which refuses when the hotbar is full.
    A refused toggle makes the command invalid, so nothing is recorded.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.systems.game_rules import GameRules


class MemorizeSpellCommand(BaseCommand):
    takes_time = False

    def __init__(self, spell_key: str) -> None:
        super().__init__()
        self.spell_key = str(spell_key)

    def to_record(self) -> Record:
        return ["memorize", self.spell_key]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        book = world.player.spellbook
        if book is None or not book.knows(self.spell_key):
            return None
        return 0 if book.toggle_memorized(self.spell_key) else None
