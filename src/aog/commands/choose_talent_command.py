"""
Classes or Structs:
    ChooseTalentCommand: Picks one of the options of the open step on the class path.

Purpose:
    This module turns a click on a talent card into a replayable action.
    Saves store the choice like any other command, so loading a run restores the same hero.
    Choosing takes no game time, because it happens between turns.

Description:
    ChooseTalentCommand implements BaseCommand with takes_time set to False.
    It asks the TalentSystem to teach the talent, which fails if it was not on offer.
    A failed choice returns None so the timeline records nothing.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.inventory_changed_event import InventoryChangedEvent
from aog.systems.faith.constants import POWER_LEARNED
from aog.systems.game_rules import GameRules


class ChooseTalentCommand(BaseCommand):
    takes_time = False

    def __init__(self, talent_key: str) -> None:
        super().__init__()
        self.talent_key = str(talent_key)

    def to_record(self) -> Record:
        return ["talent", self.talent_key]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        if not rules.talents.choose(world, self.talent_key):
            return None
        talents = {talent.key: talent for talent in rules.modifiers.talents(world.hero)}
        if world.hero.faith is not None and talents[self.talent_key].ability:
            world.hero.faith.tell(POWER_LEARNED)
        events.append(InventoryChangedEvent())
        return 0
