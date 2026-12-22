"""
Classes or Structs:
    DebugRestoreCommand: Refills health, mana or every cooldown of the player.

Purpose:
    This module gives the tester a fresh start without leaving the arena.
    Health goes to the derived maximum and every ability and spell cooldown goes to zero.
    Mana is refilled only when the character has a mana pool at all.

Description:
    DebugRestoreCommand is a BaseDebugCommand recorded as debug_restore with hp, mana or cooldowns.
    Mana is found by duck typing through the ManaRefiller, so it works before and after mana exists.
    A restore that has nothing to do is refused and therefore not recorded.
"""

from __future__ import annotations

from aog.commands.base_command import Record
from aog.commands.debug.base_debug_command import BaseDebugCommand
from aog.commands.debug.mana_refiller import ManaRefiller
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.systems.game_rules import GameRules

RESTORE_HP = "hp"
RESTORE_MANA = "mana"
RESTORE_COOLDOWNS = "cooldowns"


class DebugRestoreCommand(BaseDebugCommand):
    def __init__(self, what: str) -> None:
        super().__init__()
        self.what = str(what)

    def to_record(self) -> Record:
        return ["debug_restore", self.what]

    def _cheat(self, world: World, rules: GameRules, events: list[BaseEvent]) -> bool:
        player = world.player
        if self.what == RESTORE_HP:
            player.health.hp = rules.stats.max_hp(player)
        elif self.what == RESTORE_MANA:
            if not ManaRefiller.refill(player, rules.stats):
                return False
        elif self.what == RESTORE_COOLDOWNS:
            for key in world.cooldowns:
                world.cooldowns[key] = 0
        else:
            return False
        world.log(f"[debug] Restored {self.what}.")
        return True
