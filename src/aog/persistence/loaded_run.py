"""
Classes or Structs:
    LoadedRun: Frozen pair of a restored timeline and the map its player has explored.

Purpose:
    This module hands everything a save contains to the playing screen.
    The timeline holds the world, but the explored map belongs to the player.
    Keeping both together means that neither is forgotten on the way.

Description:
    LoadedRun is a frozen dataclass returned by the LoadGameJob and the NewGameJob.
    The LoadingState passes both parts on to the PlayingState.
    A new run starts with an empty map.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from aog.timeline.timeline import Timeline
from aog.world.exploration_memory import ExplorationMemory


@dataclass(frozen=True, slots=True)
class LoadedRun:
    timeline: Timeline
    exploration: ExplorationMemory = field(default_factory=ExplorationMemory)
