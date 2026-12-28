"""
Classes or Structs:
    TimelineSerializer: Converts timelines to save records and rebuilds them by replay.

Purpose:
    This module connects the timeline to the save format.
    Saving needs only the command records, and loading replays them from the seed.
    Replay through the normal timeline also rebuilds every rewind snapshot.

Description:
    TimelineSerializer creates a fresh world with the WorldFactory and steps each rebuilt command.
    Rewinds are replayed too, because the Echo is made of the turns that were taken back.
    Sands of Time and the rewind count are restored last, because replay itself changes them.
"""

from __future__ import annotations

from aog.commands.command_factory import CommandFactory
from aog.content.character_choice import CharacterChoice
from aog.factories.world_factory import WorldFactory
from aog.persistence.save_record import SaveRecord
from aog.systems.game_rules import GameRules
from aog.timeline.timeline import REWIND_TAG, Timeline


class TimelineSerializer:
    def __init__(self, rules: GameRules) -> None:
        self._rules = rules
        self._worlds = WorldFactory(
            rules.content, rules.stats, rules.floors, rules.abilities.keys, rules.setup
        )

    def new_timeline(self, seed: int, choice: CharacterChoice | str) -> Timeline:
        if isinstance(choice, str):
            choice = CharacterChoice(choice)
        world = self._worlds.create(seed, choice.class_key, choice.race_key)
        return Timeline(self._rules, world, choice)

    def to_record(self, timeline: Timeline) -> SaveRecord:
        actions = tuple(tuple(r) for r in timeline.journal)
        choice = timeline.choice
        return SaveRecord(
            timeline.seed,
            choice.class_key,
            actions,
            timeline.owned_sand,
            choice.race_key,
            timeline.rewinds,
            sands_revive=choice.sands_revive,
            grains=timeline.grains,
        )

    def restore(self, record: SaveRecord) -> Timeline:
        choice = CharacterChoice(record.class_key, record.race_key, record.sands_revive)
        timeline = self.new_timeline(record.seed, choice)
        for action in record.actions:
            if action[0] == REWIND_TAG:
                timeline.undo_turns(1)
                continue
            command = CommandFactory.from_record(action)
            if command is not None:
                timeline.step(command, replaying=True)
        timeline.owned_sand = record.sand
        timeline.rewinds = record.rewinds
        timeline.grains = record.grains
        return timeline
