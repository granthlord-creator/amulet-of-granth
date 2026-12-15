"""
Classes or Structs:
    TimelineSerializer: Converts timelines to save records and rebuilds them by replay.

Purpose:
    This module connects the timeline to the save format.
    Saving needs only the command records, and loading replays them from the seed.
    Replay through the normal timeline also rebuilds every rewind snapshot.

Description:
    TimelineSerializer creates a fresh world with the WorldFactory and steps each rebuilt command.
    Unknown records are skipped, which matches how the live game ignores invalid commands.
    Sands of Time are restored last, because replay itself changes them.
"""

from __future__ import annotations

from aog.commands.command_factory import CommandFactory
from aog.factories.world_factory import WorldFactory
from aog.persistence.save_record import SaveRecord
from aog.systems.game_rules import GameRules
from aog.timeline.timeline import Timeline


class TimelineSerializer:
    def __init__(self, rules: GameRules) -> None:
        self._rules = rules
        self._worlds = WorldFactory(rules.content, rules.stats, rules.floors, rules.abilities.keys)

    def new_timeline(self, seed: int, class_key: str) -> Timeline:
        return Timeline(self._rules, self._worlds.create(seed, class_key), class_key)

    def to_record(self, timeline: Timeline) -> SaveRecord:
        actions = tuple(tuple(r) for r in timeline.records)
        return SaveRecord(timeline.seed, timeline.class_key, actions, timeline.sand)

    def restore(self, record: SaveRecord) -> Timeline:
        timeline = self.new_timeline(record.seed, record.class_key)
        for action in record.actions:
            command = CommandFactory.from_record(action)
            if command is not None:
                timeline.step(command)
        timeline.sand = record.sand
        return timeline
