"""
Classes or Structs:
    FloorMusicSelector: Strategy that turns a floor number into the right music track.

Purpose:
    This module makes the music grow more uneasy as the player nears a branch's last floor.
    It reads the branches from the floor data, so longer branches stretch the same build-up.
    Every floor gets music, because a branch without its own theme borrows the default one.

Description:
    FloorMusicSelector is a Strategy that measures how deep a floor lies within its branch.
    The last floor of a branch plays the boss stage, and the floors before share the calmer stages.
    It only reads the frozen ContentRegistry, so it has no state to keep in step with rewinds.
"""

from __future__ import annotations

from aog.audio.constants import BRANCH_MUSIC, DEFAULT_MUSIC, OUTSIDE_MUSIC
from aog.audio.music_track import MusicTrack
from aog.content.content_registry import ContentRegistry


class FloorMusicSelector:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def track(self, floor: int) -> MusicTrack:
        if floor in OUTSIDE_MUSIC:
            return OUTSIDE_MUSIC[floor]
        floor = min(max(floor, 1), self._content.last_floor)
        floors = self._content.branch_floors(floor)
        branch = self._content.biome_of(floor).branch
        *build_up, boss = BRANCH_MUSIC.get(branch, DEFAULT_MUSIC)
        if floor == floors[-1]:
            return boss
        return build_up[(floor - floors[0]) * len(build_up) // (len(floors) - 1)]
