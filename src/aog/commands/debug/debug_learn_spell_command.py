"""
Classes or Structs:
    DebugLearnSpellCommand: Teaches the player one spell, or every spell with the key all.

Purpose:
    This module lets the tester try any spell without finding its tome.
    The key all teaches every spell the SpellRegistry knows at that moment.
    Old characters without a spellbook get a fresh one first.

Description:
    DebugLearnSpellCommand is a BaseDebugCommand recorded as debug_learn with a spell key.
    It goes through SpellbookComponent.learn, so the first spells also land on the hotbar.
    The registry is fixed for a session, so replaying the record teaches the same spells.
"""

from __future__ import annotations

from aog.commands.base_command import Record
from aog.commands.debug.base_debug_command import BaseDebugCommand
from aog.components.spellbook_component import MAX_MEMORIZED, SpellbookComponent
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.systems.game_rules import GameRules

ALL_SPELLS = "all"


class DebugLearnSpellCommand(BaseDebugCommand):
    def __init__(self, key: str = ALL_SPELLS) -> None:
        super().__init__()
        self.key = str(key)

    def to_record(self) -> Record:
        return ["debug_learn", self.key]

    def _cheat(self, world: World, rules: GameRules, events: list[BaseEvent]) -> bool:
        keys = rules.spells.keys if self.key == ALL_SPELLS else (self.key,)
        if any(rules.spells.get(key) is None for key in keys):
            return False
        player = world.player
        if player.spellbook is None:
            player.spellbook = SpellbookComponent()
        learned = [key for key in keys if player.spellbook.learn(key)]
        bar = f"{len(player.spellbook.memorized)}/{MAX_MEMORIZED}"
        world.log(f"[debug] Learned {len(learned)} spell(s); hotbar {bar}, pick more in Hotbar.")
        return True
