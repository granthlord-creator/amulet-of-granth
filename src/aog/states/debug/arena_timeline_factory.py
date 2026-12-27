"""
Classes or Structs:
    ArenaTimelineFactory: Builds a Timeline whose world starts in the debug arena.

Purpose:
    This module gives the debug arena the same Timeline machinery as a real run.
    Commands, rewind, future peeks, projectiles and zones then behave exactly as in play.
    The arena timeline is never handed to the save system.

Description:
    ArenaTimelineFactory is a Factory around ArenaWorldFactory, wired from the shared GameRules.
    The world depends only on the seed, race and class, so it can be built on a worker thread.
    The returned Timeline starts with an empty history, like a new run.
"""

from __future__ import annotations

from aog.content.character_choice import CharacterChoice
from aog.factories.arena_world_factory import ArenaWorldFactory
from aog.systems.game_rules import GameRules
from aog.timeline.timeline import Timeline


class ArenaTimelineFactory:
    def __init__(self, rules: GameRules) -> None:
        self._rules = rules
        self._worlds = ArenaWorldFactory(
            rules.content, rules.stats, rules.floors, rules.abilities.keys, rules.setup
        )

    def create(self, seed: int, choice: CharacterChoice) -> Timeline:
        world = self._worlds.create(seed, choice.class_key, choice.race_key)
        return Timeline(self._rules, world, choice)
