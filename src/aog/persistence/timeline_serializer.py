"""
Classes or Structs:
    TimelineSerializer: Converts timelines to save records and rebuilds them.

Purpose:
    This module connects the timeline to the save format.
    Loading unpacks the checkpoint and replays only the turns after it, which rebuilds every
    rewind snapshot.
    If that does not give the exact world that was saved, the whole run is replayed from the seed.

Description:
    TimelineSerializer steps each rebuilt command, and compares fingerprints at the end.
    Rewinds are replayed too, because the Echo is made of the turns that were taken back.
    Everything about the Time Sands and Dream Sands is restored last, because it lives outside the world.
"""

from __future__ import annotations

import hashlib
import logging
from collections.abc import Iterable, Sequence

from aog.commands.base_command import BaseCommand
from aog.commands.command_factory import CommandFactory
from aog.content.character_choice import CharacterChoice
from aog.factories.world_factory import WorldFactory
from aog.persistence.exploration_codec import ExplorationCodec
from aog.persistence.save_draft import SaveDraft
from aog.persistence.save_record import SaveRecord
from aog.persistence.world_codec import WorldCodec
from aog.systems.game_rules import GameRules
from aog.timeline.timeline import REWIND_TAG, Timeline
from aog.timeline.world_fingerprint import WorldFingerprint
from aog.world.exploration_memory import ExplorationMemory

logger = logging.getLogger(__name__)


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

    def draft(
        self, timeline: Timeline, exploration: ExplorationMemory | None = None
    ) -> SaveDraft:
        """Copy everything a save needs; quick enough to do between two frames."""
        choice, world = timeline.choice, timeline.world
        progression = world.hero.progression
        record = SaveRecord(
            timeline.seed,
            choice.class_key,
            tuple(tuple(r) for r in timeline.journal),
            timeline.owned_sand,
            timeline.dreams,
            choice.race_key,
            timeline.rewinds,
            sands_revive=choice.sands_revive,
            grains=timeline.grains,
            boss_sand_spent=timeline.boss_sand_spent,
            paid_floors=tuple(sorted(timeline.paid_floors)),
            hero_name=choice.name,
            level=progression.level if progression is not None else 1,
            floor=world.floor,
            fingerprint=self._fingerprint(timeline),
            explored=ExplorationCodec.encode(exploration or ExplorationMemory()),
        )
        return SaveDraft(record, timeline.checkpoint())

    def to_record(self, timeline: Timeline) -> SaveRecord:
        return self.draft(timeline).finish()

    def restore(self, record: SaveRecord) -> Timeline:
        quick = self._from_checkpoint(record)
        if quick is not None and self._is_exact(quick, record):
            return quick
        choice = self._choice(record)
        timeline = self.new_timeline(record.seed, choice)
        self._replay(timeline, record.actions)
        if quick is not None and not self._is_exact(timeline, record):
            # The rules have changed, so the world as it was saved is closer to the truth.
            timeline = quick
        return self._settle(timeline, record)

    def _from_checkpoint(self, record: SaveRecord) -> Timeline | None:
        """The run rebuilt from its checkpoint, or None when that is not possible."""
        if record.checkpoint is None:
            return None
        try:
            start = WorldCodec.decode(record.checkpoint, self._rules.content)
            told = record.actions[: start.position]
            timeline = Timeline.resume(
                self._rules,
                self._choice(record),
                start,
                self._history(told),
                [list(action) for action in told],
            )
            self._replay(timeline, record.actions[start.position :])
        except Exception:  # A damaged checkpoint can fail anywhere, and the replay still works.
            logger.warning("replaying the whole run, its checkpoint is unusable", exc_info=True)
            return None
        return self._settle(timeline, record)

    @staticmethod
    def _choice(record: SaveRecord) -> CharacterChoice:
        return CharacterChoice(
            record.class_key, record.race_key, record.sands_revive, record.hero_name
        )

    @staticmethod
    def _settle(timeline: Timeline, record: SaveRecord) -> Timeline:
        timeline.owned_sand = record.sand
        timeline.dreams = record.dreams
        timeline.rewinds = record.rewinds
        timeline.grains = record.grains
        timeline.boss_sand_spent = record.boss_sand_spent
        timeline.paid_floors = set(record.paid_floors)
        return timeline

    @staticmethod
    def _replay(timeline: Timeline, actions: Iterable[Sequence[str | int]]) -> None:
        for action in actions:
            if action[0] == REWIND_TAG:
                timeline.undo_turns(1)
                continue
            command = CommandFactory.from_record(action)
            if command is not None:
                timeline.step(command, replaying=True)

    @staticmethod
    def _history(actions: Iterable[Sequence[str | int]]) -> list[BaseCommand]:
        """The commands that still count after every rewind, without running any of them."""
        history: list[BaseCommand] = []
        for action in actions:
            if action[0] == REWIND_TAG:
                while history and not history.pop().takes_time:
                    pass
                continue
            command = CommandFactory.from_record(action)
            if command is not None:
                history.append(command)
        return history

    @classmethod
    def _is_exact(cls, timeline: Timeline, record: SaveRecord) -> bool:
        return cls._fingerprint(timeline) == record.fingerprint

    @staticmethod
    def _fingerprint(timeline: Timeline) -> str:
        """A short text that differs as soon as any part of the world does."""
        state = repr(WorldFingerprint.of(timeline.world))
        return hashlib.sha256(state.encode()).hexdigest()
